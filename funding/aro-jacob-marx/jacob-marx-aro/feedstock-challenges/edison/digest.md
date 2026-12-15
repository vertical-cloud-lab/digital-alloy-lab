# Digests of the first-wave Edison answers

Condensed from the `## Answer` section of each file in [`results/`](results/) on 2026-10-06 by five parallel reader agents, one per group of answers, working only from those files. Numbers and quotes are Edison's; "my flag" and "my note" mark the reader's own observations. Edison's "not found" statements are bounded searches, not proof of novelty. Verify a DOI or number against the paper before quoting it in a white paper.

The roadmap and Army-needs answer (`00b`) is digested last. Read the open-ended answer (`00-open-feedstock-grand-challenges.md`) directly; it is short enough.

## A digest: printability gap (01), nanoparticle dispersion (02), ODS without milling (03), precedent p1

Source: `funding/aro-jacob-marx/jacob-marx-aro/feedstock-challenges/edison/results/` (Edison paperqa3 answers, 2026-10-06). Digested from each "## Answer" section; reference lists used only to resolve citations. Quoted text is Edison's wording; DOIs are copied as given.

---

## 01: The printability gap (`01-unprintable-alloys.md`, task 57c4f6ef)

### 1. Challenge
No validated, composition-general theory predicts crack-free fusion AM. The open problem is the "joint response of feedstock chemistry and particle architecture, rapid-solidification path, available nuclei, liquid-film feeding, remelting, and local mechanical restraint", tested blind on held-out compositions.

### 2. Age and history
"Approximately 45 years old as a hot-tearing problem"; the powder-bed version is newer.
- 1981 Clyne & Davies (no DOI verified).
- 1984 Hunt, CET: 10.1016/0025-5416(84)90201-5.
- 1999 Rappaz–Drezet–Gremaud (EPFL).
- 2015 Kou (Wisconsin).
- 2017 Martin…Pollock (HRL/UCSB).
- 2019 Zhang…Easton.
- 2020 Todaro, ultrasound in Ti-6Al-4V: 10.1038/s41467-019-13874-z.
- 2024 Chen…Easton; 2024 Wimmer.
- 2025 Maile/Payton.

Other DOIs are in section 9.

### 3. Why still open
"Coupled kinetics, transport, interface physics and missing measurements", not cost.
- Scheil cannot supply undercooling, active nuclei, wetting, permeability, strain rate or remelt liquation.
- Kou's index overpredicted Al–Mg cracking.
- RDG predicts only first-void initiation.

Results so far:
- Martin: 1 vol% Zr gave ~5-µm grains (~100-fold finer), no observed cracks, and ~80% higher strength than AlSi10Mg.
- Zhang: Ti–8.5Cu gave ~9.6-µm grains vs ~120 µm.
- Chen: a process-only pulse halved crack volume (0.0020 to 0.0010 mm³) but did not eliminate cracks.
- Wimmer: 2, 4 and 6 wt% Si progressively reduced cracking in 7075.

### 4. Settled vs contested
Settled: poorly fed liquid films plus tension cause cracks, and strong nucleation or constitutional supercooling defeats columnar growth.

Contested:
- Crack origin: RDG cavitation, or growth of pre-existing pores and oxides.
- Solidification cracking, or liquation at reheated boundaries.
- CET: particle activation, solutal undercooling, or dendrite fragmentation.
- Refractories: liquid films, or DBTT, oxygen and keyholes.
- Whether grain refinement is causal at all.

### 5. What a solution unlocks
An "uncertainty-qualified design rule": the minimum active-nucleus or feeding change for a crack-free window, with stated failure limits. Army relevance is lighter load-bearing hardware and repair of difficult alloys, which Edison calls "a proposed relevance argument". It maps to Thrust 1 (nucleation kinetics) and Thrust 2 (precursor control).

### 6. Feedstock lever
- Melt: solute and nucleants.
- Droplet: size and gas.
- Powder surface: measured inoculant density.
- Blend: reactive mixtures.

Process tuning "cannot create a missing element or designed stable heterogeneous interface". Feedstock cannot fix keyholing or restraint. The reactive hypothesis is whether a precursor forms an Al₃Zr- or TiB₂-type interface "in the liquid before epitaxial growth crosses the pool". Use a prealloyed powder of the same composition as the control.

### 7. Mechanism questions for this lab
- **A. Nuclei or freezing path?** Zr treatment vs a solute-only control at equal composition. Decisive: EBSD grain centers indexed to particles.
- **B. Feeding or CET?** A factorial of Si in 7075 × inoculation. Decisive: does cracking fall at equal grain size?
- **C. Solidification or liquation?** Registered partner single, overlap and multilayer tracks. Timing needs synchrotron.
- **STIR:**
  - Alloys: 6061 or 7075, plus an Al–Cu reference.
  - Replicated rePowder heats: control, solute change, and Zr/TiB if safe.
  - EBSD of particles by size bin, then partner tracks.
  - Blind-rank a held-out condition.
- **3-year:** external pyrometry and synchrotron for droplet nucleation. Fit a model separating CET, feeding and liquation, and blind-test it on 2xxx/6xxx/7xxx.
- **Atomizer:** gives only size-conditioned outcomes and modeled cooling "ranges", not nucleation temperatures or cracking strain. Droplets are "not a standalone hot-cracking test".

### 8. Groups and funding
Groups: Pollock, Easton–Qiu–Zhang, Kou, Henein (droplet undercooling), Payton, Wen Chen, Rollett/Webler.

Awards:
- ARO MURI W911NF-25-2-0164: Pollock 2026, 10.1007/s11661-026-08110-5.
- ARO W911NF1910097 and ARL W911NF2020256: non-fusion Al7075–BNNT work, 10.1007/s42114-024-01173-1.
- ONR N00014-21-1-2660: Sohn 2025.
- DOE/LLNL DE-AC52-07NA27344: tungsten.

Martin 2017 was HRL-funded. No AFOSR or Marx-program award was verified.

### 9. Top papers
- RDG 1999: 10.1007/s11661-999-0334-z
- Kou 2015: 10.1016/j.actamat.2015.01.034
- Martin 2017: 10.1038/nature23894
- Zhang 2019: 10.1038/s41586-019-1783-1
- Chen 2024: 10.1038/s43246-024-00522-3
- Wimmer 2024: 10.1007/s40964-023-00523-7
- Maile 2025: 10.1007/s40192-025-00403-8
- Gianoglio 2021 (cooling of atomized Al–Cu): 10.1007/s11661-021-06325-2

### 10. Edison's verdict
The challenge is less open than its premise. The claim that 2xxx, 6xxx and 7xxx alloys "cannot be printed crack-free is too strong". Unmodified 2024 printed crack-free by process alone: >98.1% density, ~300 ± 15 MPa UTS at 200 W and 100 mm/s. Modified 6061/7075 also print. What is open is a transferable, measured theory.

Surprises:
- More physics-based feeding did not improve rankings (Maile).
- Equiaxed grains are "neither a universal prerequisite nor sufficient".
- Earlier droplet undercoolings were inferred, not measured.

### 11. Claims flagged uncertain/inferred or shaky
- The Clyne–Davies DOI is unverified.
- Kou's Acta DOI comes only via Maile's references.
- The Xi 2024 (10.1089/3dp.2022.0207), Hunt and Todaro DOIs are absent from the reference list.
- Bogno 10.7939/r3zw1963r is a repository DOI.
- The STIR plan is "a feasible inference".
- The group list is unverified.

---

## 02: Nanoparticle dispersion in melts (`02-nanoparticle-dispersion-in-melts.md`)

### 1. Challenge
Predict and control how much ceramic is incorporated, stays individually dispersed and survives "melt → flowing film → droplet → solid powder → remelt". The measure is retained fraction and its variability, not the nominal addition.

### 2. Age and history
MMCs date to the 1970s, and Eskin treated Al melts ultrasonically in 1965 and 1988. Nanoparticles were "recognized by the 1990s, explicitly articulated and experimentally attacked in the 2000s". Li group (DOIs in section 9 unless given):
- **2004 Yang, Lan & Li:** A356 at 20 kHz, with applied power "80 W, not 600 W".
  - ≤30-nm SiC at 0.5–2 wt.%; at 2 wt.%, ~50% higher as-cast yield.
  - <30% of the SiC oxidized, and clusters remained.
- **2007 Yang & Li:** 10.1115/1.2194064. **2008 Cao, Konishi & Li (Mg):** 10.1115/1.2823086.
- **2008 Li, Yang & Weiss (no DOI):** 17.5 kHz, ineffective below 2.2 kW, best at ~700 °C/3.0 kW. Strength roughly doubled (~100%) relative to T6 A356.
- **2015 Chen:** 1 vol.% ~60-nm SiC, then evaporation to reach 14 vol.%.
  - Modulus 86 ± 5 vs 44 ± 5 GPa; micropillar yield 710 ± 35 MPa.
  - Self-stabilization assumes wetted surfaces: a well of −12.17 zJ vs kBT ≈ 13.8 zJ.
- **2019 Lin:** salt-assisted TiC powder; reflectivity fell from 58.12% to 7.46%.
- **2019 Sokoluk:** a 1.7 vol.% TiC 7075 filler gave crack-free welds, 531 ± 19 MPa after T6.

### 3. Why still open
- Wetting of oxide-covered pairs.
- Aggregation kinetics.
- Transport across the free surface into every droplet.
- Interfacial reactions.
- A measurement gap: a micrograph is not batch retention.

It is not impossible in general, since Mg–NbC wets. More power can hurt through shielding: ~15.4 ± 1.9 MPa at 228 W but 9.4 ± 1.7 MPa at 538 W. What is missing is "a coupled kinetic/transport–interfacial selection law".

### 4. Settled vs contested
Settled: cavitation and streaming both occur, shielding is real, fast freezing can engulf particles, and Al–TiB₂ powders retain reinforcement.

Contested:
- Cavitation microjets vs streaming. Newer imaging suggests "progressive surface erosion".
- Sonocapillary infiltration vs a changed contact angle, which was never measured on nanoparticles.
- Oxide-film rupture vs favorable chemistry. Mg–NbC wets without external fields, as shown in a 1-kg, 1-vol.% casting.

### 5. What a solution unlocks
Printable lightweight Al/Mg, crack-resistant alloy repair, and wear- and heat-tolerant parts. On DoD, there is an ORNL 2024 missile-alloy inoculant report (10.2172/2397436); Army relevance stands "as a mission hypothesis".

### 6. Feedstock lever
- Choose where the ceramic sits (embedded, surface or blended), its number density, residues and absorptivity.
- At the droplet, choose engulfment, last-to-freeze sweep, skin, or loss.
- Use in-situ Ti/B or master alloys instead of wetting dry ceramic.

A laser cannot "reconstruct missing ceramic" (Edison's inference).

### 7. Mechanism questions for this lab
- **Q1. Where is ceramic lost?** Decisive: mass and distribution in the charge, quenched melt, crucible, outlet, plate, rejects and each sieve bin, with mass balance.
- **Q2. Precursor or dry nanoparticles?** Decisive: retained fraction and skin-to-core maps at matched measured addition.
- **Q3. Does freezing, then LPBF, keep the dispersion?** Decisive: radial profiles vs diameter. Particles below 100 nm need external TEM.
- **STIR:** a "go/no-go map of mass balance and powder retention", not cavitation physics. It needs purchased ceramic.
- **3-year:** a regime diagram for Al–TiB₂ vs Al–SiC or Mg–NbC.
- **Atomizer:** melts up to ~1,300 °C, fractionates and audits losses. It has no Li-style immersed "80-W/3-kW" sonication and cannot prove 30-nm dispersion.

### 8. Groups and funding
Groups: Xiaochun Li (not Xiaopeng Li), Eskin/Tzanakis, Shanghai Jiao Tong with KU Leuven, Jedynak/AMAZEMET, Nadendla.

Funding:
- NIST: Chen 2015.
- NSF 1538694 and CMMI-1631873: Lin 2019.
- EPSRC/FP7: Eskin.
- NSFC 51201099/51301108: Chen 2017.

"No specific ARO, ARL, ONR or AFOSR award for these central Li/Eskin atomization papers was verified."

### 9. Top papers
- Yang 2004: 10.1016/j.msea.2004.03.073
- Chen 2015: 10.1038/nature16445
- Eskin 2019: 10.1016/j.ultsonch.2018.12.028
- Chen 2017: 10.3390/app7030250
- Lin 2019: 10.1038/s41467-019-12047-2
- Sokoluk 2019: 10.1038/s41467-018-07989-y
- Jedynak 2024: 10.21741/9781644903131-17
- Nadendla 2026: 10.1038/s41467-026-71671-x

### 10. Edison's verdict
"Neither 'put nanoparticles into aluminum' nor 'atomize a composite melt' is an unsolved grand challenge". Predictive retention is what remains open.

Surprises:
- Jedynak 2024 already ran an induction rePowder on AlSi9Mg–20 vol.% SiC (29.2 µm, 1,100 °C, 40 or 60 kHz). It recovered ~3.5% SiC, with segregation and clogging.
- Chen 2017 gas-atomized in-situ TiB₂ powder.
- Chen 2015's 14 vol.% came from evaporation.
- The GPa headlines are micropillar compression.

### 11. Claims flagged uncertain/inferred or shaky
- The 2008 A356 paper has no DOI.
- The 2007 and 2008 papers were not read, and their DOIs (plus Tzanakis 10.1016/j.ultsonch.2015.04.029) are second-hand.
- Jedynak's output % is image-derived, and its powder sizes conflict (~170/120 µm vs 88.2–120 µm).
- Self-stabilization is modeled.
- The ORNL title differs between the text and the reference list.

---

## 03: ODS without mechanical alloying (`03-ods-without-mechanical-alloying.md`)

### 1. Challenge
Feasibility is not the issue. The open problem is "predictive control of where oxygen and oxide-forming elements go, and whether a useful population of small, separated internal oxides survives the sequence from melt to droplet to consolidated or remelted part".

### 2. Age and history
"The challenge predates Benjamin": 1950s SAP used native Al-powder oxide.
- 1954 Gregory & Grant: 10.1007/BF03398006.
- 1970 Benjamin: ~48 h milling.
- 1995 Redsten…Dunand, cast ODS Al: 10.1016/0921-5093(94)09741-0.
- 2008–2012 Rieken/Anderson (Ames), GARS. Thesis: 10.2172/1048516.
- 2018 Pazos/Ordás, STARS.
- 2018 Sridharan (ORNL), DED.
- 2022 Saptarshi/Horn, GARS by LPBF.
- 2023 Smith (NASA), GRX-810.
- 2026 Felber, Yule & Jägle, slag.

Other DOIs are in section 9.

### 3. Why still open
"Coupled interfacial thermodynamics, reaction kinetics and transport—not simply manufacturing cost".
- Oxide must be engulfed rather than float.
- Aggregates trap gas.
- Residence time feeds slag and consumes reactive elements.
- Fast freezing can lock in skins.

Nominal charge, skin oxygen and internal fraction "are different quantities". By route, with Edison's calculated N^-1/3 spacing in brackets:
- Milling: ~1–5 nm, 10²³ m⁻³ [≈22 nm].
- GARS+HIP: ≈0.5 vol%, ≈3 × 10²¹ m⁻³ [≈69 nm].
- STARS: <50 nm, 10²⁰–10²² m⁻³ [≈215–46 nm].
- GARS-LPBF: median 34 nm, 1.7 × 10²⁰ m⁻³ [≈181 nm], 99.8% dense.
- DED: ≈97 nm, ≈2 × 10¹⁸ m⁻³ [≈794 nm].
- GRX-810: post-build statistics unverified.

### 4. Settled vs contested
Settled: precursor chemistry bypasses milling, a GARS Cr-rich skin feeds oxygen to Y-bearing interiors, and droplet size changes skin and segregation.

Contested:
- Engulfment vs rejection.
- Inheritance vs re-precipitation vs internal oxidation.
- Whether stability comes from diffusivity, oxide structure or interfacial energy.

Cavitation de-agglomeration has been shown only in water, and a 2025 vibrating-film study found no bubbles. In Fe–Ti/CO₂, nanoparticles precede and feed the slag.

### 5. What a solution unlocks
A transferable precursor rule for thermally stable lightweight structural and thermal-management alloys. "Specific Army component qualification is an inference."

### 6. Feedstock lever
Levers are solute location, oxygen dose, oxide chemistry, skin thickness and droplet freezing. At Ames, a ~2 µm droplet had a ~10 nm skin, ~20 µm powder ~105 nm. Lasers cannot undo powder history in unmelted feedstock, but remelting can erase dispersions. Native Al oxide helps but is dangerous as an interparticle film. "Frequency alone determines neither local pressure nor proven cavitation"; streaming or short residence could mimic its effects.

### 7. Mechanism questions for this lab
- **A. Breakup or selection?** At a fixed size bin, does amplitude cut internal agglomerates? Decisive: blinded core/rim SEM/EDS plus mass balance.
- **B. Oxygen reservoir or inert inclusion?** Vary oxide chemistry at matched composition. Decisive: oxide location and phase, plus bulk O assay.
- **C. Survival or re-formation on printing?** Decisive: partner TEM/STEM-EDS on powders with different oxide locations.
- **STIR:** CP Al with Al₂O₃ at ~100 g.
  - Design: zero vs one charge × two residence times × two amplitudes, with ≥3 batches each.
  - Success is a repeatable internal-vs-surface shift; plate build-up is a valuable negative.
  - It will not reach 1–5 nm ODS.
- **3-year:** Al and Cu oxides with TEM, APT, O assays and cavitation diagnostics.
- **Atomizer:** no steel/Ti/Ni GARS. Ar/He cannot mimic oxygen-enriched GARS.

### 8. Groups and funding
Groups: Ames (Anderson), NC State (Horn, Kaoumi), NASA Glenn/OSU, Ceit, ORNL, Jägle, BCAST/Oxford Brookes.

Funding:
- DOE: DE-AC02-07CH11358 (Ames), DE-AC02-06CH11357 (APS facility), EERE DE-EE0010212.
- NASA: ARMD and STMD.
- Euratom: 633053.

There is "no verified ARO, ARL, ONR or AFOSR award" for this hypothesis.

### 9. Top papers
- Benjamin 1970: 10.1007/BF03037835
- Rieken 2012: 10.1016/j.jnucmat.2011.08.015
- Pazos 2018: 10.1016/j.nme.2018.06.014
- Sridharan 2018: 10.2172/1658016
- Saptarshi 2022: 10.1007/s11837-022-05418-6
- Priyadarshi 2022 (water-horn caveat): 10.1007/978-3-030-92529-1_21
- Smith 2023: 10.1038/s41586-023-05893-0
- Felber 2026: 10.1007/s40964-026-01856-9

### 10. Edison's verdict
"Not an unsolved feasibility problem": GARS, STARS and GRX-810 avoid milling, and cast ODS Al dates to 1995. Non-milled dispersions are coarser and sparser (1.7 × 10²⁰ vs 10²³ m⁻³). In-atomizer cavitation is "a hypothesis". The Cu–Al internal-oxidation example actually used milling.

### 11. Claims flagged uncertain/inferred or shaky
- The spacings are calculated, not measured.
- Rieken's density assumes a 100 nm foil.
- The SAP and Redsten numbers were not retrieved, and several DOIs are second-hand.
- Felber's reference-list entry names Gibson, Rosen, Stucker and Khorasani as authors.
- "20 kHz" came from the prompt; Jedynak's rePowder used 40 or 60 kHz.

---

## p1 precedent: ultrasonic atomization of a nanocomposite melt (`p1-...md`, task 90d37fe6)

**Answer: partial.** Edison: "Yes for a ceramic-particle-reinforced melt, but I found no verified demonstration for the narrower case of ceramic nanoparticles remaining dispersed inside powder made by vibrating-sonotrode or vibrating-plate atomization."

**Closest precedents:**
- **Jedynak, Härtel, Pippig & Choma 2024, 10.21741/9781644903131-17.** This was true ultrasonic atomization: AMAZEMET rePowder (plasma and induction), plus an ATOLab+ arc unit.
  - Feed: cast AlSi9Mg with 20 vol% SiC averaging 29.2 µm (micro, not nano).
  - Measurement: BSE-SEM contrast analysis of polished powder cross-sections.
  - Result: "about 2 reported %" SiC after plasma and "3.5 reported %" after arc or induction. The units are not comparable to the feed, so this is not a mass-balance retention figure.
  - Causes: dissolution for plasma/arc. For induction: segregation in the residual crucible metal, poor flow and nozzle clogging.
  - Changing induction settings did not recover SiC. The authors concluded the composite structure was not achieved and suggested stirring.
- **Yang, Lan & Li 2004, 10.1016/j.msea.2004.03.073.** An immersed 20-kHz probe dispersed ≤30-nm SiC in A356, which was bulk-cast, not atomized. Some SiC oxidized to SiO₂.
- **Lin et al. 2019, 10.1038/s41467-019-12047-2.** Salt-assisted (NaCl/KCl) immersed-probe processing of Al with 40–60-nm TiC, then salt dissolution. TiC sat on powder exteriors and inside cores; higher loading pushed more inside. This was not plate atomization.
- (File 02 adds Chen 2017, 10.3390/app7030250: gas-atomized in-situ TiB₂ Al powder, not ultrasonic.)

**What remains undone:**
- Sonotrode or plate atomization of a melt with pre-dispersed ceramic nanoparticles (Al–SiC, Al–TiB₂, Al–TiC, Al–Al₂O₃ or Mg–SiC), showing uniform embedding inside recovered powder.
- Per-grain spatial mapping.
- Rigorous mass-balance retention.

Edison's caveat: "This is a limit of the located evidence, not proof that such an experiment has never been performed."


## B digest: high-temperature Al (04), reactive synthesis and sintering (05), oxide films and interstitials (06), precedent p3

Source: `funding/aro-jacob-marx/jacob-marx-aro/feedstock-challenges/edison/results/` (Edison paperqa3 answers, 2026-10-06). Digested from each "## Answer" section; reference lists used only to resolve citations. Text in quotation marks is Edison's wording. DOIs are copied as given in the files. "My flag" marks my own reading of the file (no web check).

---

## 04: High-temperature aluminum, 250–400 °C (`04-high-temperature-aluminum.md`, task 4b204c4b)

### 1. Challenge
Make an Al alloy that is printable and reliably load-bearing in prolonged 250–400 °C service, with sustained tensile and creep strength, ductility/fatigue resistance and reproducible bulk manufacture "in the same material".

### 2. Age and history
About 70 years.
- 1950s SAP (oxide dispersion): Grant, Preston & Lenel 1957, 10.1007/BF03398498 (a contemporary milestone, not the invention).
- 1980s rapid solidification/PM: Skinner et al. Al–Fe–V–Si (no DOI found); Baeslack et al. 1988, Al–8Fe–4Ce, 10.1007/BF00720737; Murty & Koczak 1989, 10.1007/BF01107435; Lee et al. 1991, 10.1016/0921-5093(91)90802-T.
- 2011 L1₂: Booth-Morrison, Dunand & Seidman, 400 °C coarsening, 10.1016/j.actamat.2011.07.057.
- 2017–2026: Sims, Rios, Weiss cast Al–Ce, 10.1039/C7MH00391A; Plotkowski/Shyam (ORNL) LPBF Al–Ce–Mn 2020, 10.1016/j.actamat.2020.07.014; ORNL/Boeing DuAlumin-3D report 2024, 10.2172/2301648; Al–Ce–Mg 2026, 10.1007/s44492-026-00011-3.
- Michi et al. 2022 review: "only about 15%" of AM studies examined tested elevated-temperature properties.

### 3. Why still open
Coupled thermodynamics, transport and interfaces, not cost. Soluble additions supersaturate but their precipitates coarsen. Near-insoluble ones form stable intermetallics but leave little solute and risk coarse brittle primaries. Slow diffusion delays ripening and useful precipitation alike. Ce solubility is ~0.05 wt.% near 642 °C; Ce diffusivity at 500 °C is "about 10,000-fold below Cu's".
- Al–Fe–V–Si: ~16–37 vol.% dispersoids, but 100 h at 480 °C cut elongation 16.1% to 7.8% and toughness 34.9 to 16.1 MPa√m (room-temperature tests).
- Clean vs air-exposed Al–Ti–Fe–Cr powder: >300 MPa/11% vs 256 MPa/6.3% at 300 °C (H 2.83 vs 6.43 mL/100 g).
- Cast Al–Ni + 0.6 wt.% Zr doubled RT yield but did not retain it at 300 °C.
- DuAlumin-3D (Al–9Ce–4Ni–0.5Mn–1Zr wt.%) beat 2219-T61 in short-term tests through 398–400 °C, with 5–11% RT elongation and a build-direction ductility dip.
- Al–10Ce–4Mg kept 88% of RT strength after a 100 h, 300 °C exposure, but only 39% of RT UTS when tested at 300 °C.

### 4. Settled vs contested
Settled: stable second phases beat age hardening; Ce eutectics are stable; rapid solidification traps Zr/Sc; powder oxide/H history affects bonding; hot, post-exposure and creep data are not interchangeable. The review favors high-intermetallic and ceramic-dispersion architectures above ~250 °C, if ductility is solved (RT elongation 1–12% and 3–18%).
Contested:
- Creep threshold: particle detachment/climb vs load partition into intermetallics vs solute drag (n ≈ 3) vs boundary pinning.
- Long-term loss: ripening vs melt-pool-boundary cavitation.
- Ductility dip: dynamic strain aging vs melt-pool-boundary damage.

### 5. What a solution unlocks
Lighter heat exchangers, powertrain and aerospace parts now in Ti or steel. Army/DoD: lighter ground-vehicle propulsion and thermal management ("proposed applications, not verified Army qualification programs"). ARO: Thrust 1 (primary-intermetallic nucleation vs solute trapping); Thrust 2 (ultrasonic atomization, reactive precursors).

### 6. Feedstock lever
"A fully molten LPBF track regenerates its own eutectic spacing, solute trapping, and most precipitates." Powder cell spacing therefore does not survive. What persists: composition and impurities, particles that survive or seed nucleants (primary Al₃(Zr,Sc)), and oxide/reaction products. Frequency sets droplet size, not a known cooling rate.

### 7. Mechanism questions for this lab
- **A.** Does faster droplet solidification shift Zr from primary Al₃Zr into the matrix and raise aging response? Decisive: size-matched lots; pre/post-aging XRD, SEM/EDS particle counts and hardness on powder and printed coupons.
- **B.** Does a preformed Ce–Ni eutectic change printed material after complete remelting? Decisive: fixed partner LPBF; SEM/EBSD/XRD of melt-pool center, boundary, HAZ. Null: erased. An effect only at partial-remelt boundaries locates the real lever.
- **C.** Does a TiB₂-compatible inoculant or very-low-dose Fe₂O₃ raise equiaxed fraction without oxide-lined pores? Decisive: blinded pore statistics, EBSD and fracture origins vs air-exposed controls.

STIR: Al–Ce–Ni–Zr or Al–Ce/Al–Zr; replicated ~100 g runs varying atmosphere, superheat and droplet size; partner coupons at fixed settings. Success is "a reproducible causal feedstock-to-remelt effect or a rigorous null result".
3-year: composition × cooling × inoculant × oxide maps; O/H; TEM/APT; interrupted 250–400 °C creep.
Atomizer: Al-rich charges via master alloys. It cannot melt Ni/Fe/Zr, act on the LPBF melt pool, remove native oxide, creep-test or give absolute cooling rates.

### 8. Groups and funding
- ORNL (Plotkowski, Shyam, Dehoff): DOE EERE AMO and VTO, DE-AC05-00OR22725; DuAlumin-3D MDF-TC-2020-185 with Boeing.
- LLNL/ORNL Sims–Rios–McCall (DOE).
- Dunand/Seidman; Takata/Suzuki (LPBF Al–Fe).
- RPI/Iowa State/Ames/GE: DOE DE-EE0010219.
- No verified ARO, ARL, ONR or AFOSR award.

### 9. Top papers
1. Michi et al. 2022, 10.1080/09506608.2021.1951580
2. Sims et al. 2017, 10.1039/C7MH00391A
3. Plotkowski et al. 2020, 10.1016/j.actamat.2020.07.014
4. Plotkowski, Dehoff & Cochran 2024, 10.2172/2301648
5. Nagaishi, Yamasaki & Kawamura 2007, 10.1016/j.msea.2006.02.383
6. Booth-Morrison, Dunand & Seidman 2011, 10.1016/j.actamat.2011.07.057
7. Park, Ahn & Kim 1994, 10.1016/0921-5093(94)90427-8
8. Singh et al. 2026, 10.1007/s44492-026-00011-3

### 10. Edison's verdict
Less open than it looks: the claim that no Al alloy keeps useful strength at 250–400 °C "is false". What remains open is creep, ductility and reproducible printing in one alloy.
Key surprise: full LPBF remelting erases atomizer-made rapid-solidification structure. Pitch composition, surviving nucleants and surface chemistry, not fine powder microstructure. Retention metrics are often conflated (88% vs 39%).

### 11. Claims flagged uncertain/inferred or shaky
- Edison flagged: no DOI for SAP's origin or Skinner's paper.
- Edison flagged: Liu, Michi & Dunand 2019 (10.1016/j.msea.2019.138440) and Plotkowski 2020 were not read in full.
- Edison flagged: nucleant survival is a hypothesis; Army uses are proposals.
- My flag: the 1957, 2011 and 2020 DOIs come via the review, not the reference list.
- My flag: the 2024 report is tagged "ArXiv" with an OSTI DOI; Takata/Suzuki has no reference.
- My flag: furnace, hardness tester and hot-test fixtures are unconfirmed.

---

## 05: Reactive synthesis and sintering (`05-reactive-synthesis-and-sintering.md`, task 6fd5c085)

### 1. Challenge
Predict, from a specified particle-level reactant/oxide architecture, the pathway and timing of reinforcement formation together with bonding and defects under rapid heating. This is Edison's narrowing: "make Al–TiB₂ printable" is already done.

### 2. Age and history
SHS is about 60 years old; the documented control problem is about 50.
- 1967 SHS discovery (Merzhanov, Borovinskaya, Shkiro); 2008 retrospective, 10.3103/S1061386208040079.
- 1977 Itin & Naiborodenko: heat release, intermediate phases and swelling in Ni–Al, Fe–Al, Cu–Al compacts, 10.1007/BF00793778.
- 1992 Yi, Petric & Moore, Ti–Al thermal explosion, 10.1007/BF01165971.
- 1998 Lakshmi, Lu & Gupta, salt-route Al–TiB₂ at 850 °C, 10.1016/S0924-0136(97)00225-2.
- 2000 Bernard, Gaffet et al., 30-ms synchrotron XRD, 10.1107/S0909049599013540.
- 2001 Anderson & Foley (Ames): the atomization-stage Al surface film changes sintering, 10.1002/sia.1087.
- 2009–2010 Johns Hopkins (Weihs, Hufnagel): 10.1063/1.3087490; 10.1063/1.3428471.
- 2020 Reese, Shahani, Taub: competing Al–TiC pathways, 10.1007/s11661-020-05786-1.

### 3. Why still open
"Coupled, architecture-dependent transport and interfacial kinetics", plus no observation at millisecond scale. Reaction heat changes melting and gas escape, product shells block transport, and cooling can select phases absent at peak temperature.
- Ti–Al: ~70%-dense pellets gave only 48–58% density as heating rose from 10 to 50 K/min.
- Fe–Al infiltration: <0.5% porosity in places, nearly 8% elsewhere.
- TiB₂/2024 LPBF: 2 wt.% gave 0.09 ± 0.03% pores (vs 1.86 ± 0.64%); 4 wt.% gave peak elongation; 8 wt.% gave peak strength, 422 ± 3.1 MPa.
- At ~10⁶–10⁷ K/s, Al-rich liquid and AlNi form first.
- LPBF Al–Zr blends: Al₃Zr at 12 ms; alloying in <1 ms.

### 4. Settled vs contested
Settled: Al powder films carry hydrogen (~800 ± 50 ppm O controlled vs 3300 ± 40 ppm air-atomized); reactant spacing sets rate; TiB₂ loading has an optimum; N₂ atomization alone does not make AlN in flight.
Contested:
- Ni–Al swelling: shell transport vs liquid redistribution vs volume change vs Kirkendall vacancies vs gas (Itin: gas alone is insufficient).
- Al–TiC route: Al₃Ti + dissolved C vs dissolved Ti + solid C vs both dissolved.
- α-Al nucleant: TiB₂ vs TiAl₃ vs Ti-rich boride layers.

### 5. What a solution unlocks
More printable Al alloys with controlled ceramic fraction, bonding and defects. Army/DoD (inference): lighter wear-resistant or repairable parts and shorter qualification for distributed manufacturing. The ARO deliverable is a falsifiable pathway-vs-architecture map. ARL already funded reactive elemental Al–Sc/Zr LPBF.

### 6. Feedstock lever
The powder sets which reactants touch, diffusion distance, shell continuity, and oxide and gas inventory. A laser "cannot retroactively provide a missing interface or remove water sealed beneath a shell."
Tried: Ni-plated Al core–shell (incomplete); atomized droplets with preformed TiB₂; boron-functionalized AlTiMgSi forming TiB₂ in print (Lupi 2026).
Below 1300 °C: Al + solid Ti gives Al₃Ti; thermite Al–TiC runs at 770–860 °C bulk, but local spikes "can exceed 1300 °C". Ni-, Ti- and Fe-aluminide products cannot be atomized here.

### 7. Mechanism questions for this lab
- **A.** Does a continuous Al₃Ti layer stop Ti dissolution before droplets freeze? Shell control predicts concentric rims that scale with Ti size. Decisive: SEM/EDS and XRD/EBSD of size-classified droplets vs the cast charge.
- **B.** Are pores from oxide/hydroxide gas or from reaction-driven redistribution? Decisive: pore location vs consumed reactants and vs powder storage. Gas identity needs TGA–MS later.
- **C.** Does boron on Ti-containing particles change when TiB₂ nucleates vs a blend? Decisive: coated vs blended XRD/SEM/EBSD. Timing needs synchrotron single tracks.

STIR: "Al–Ti → Al/Al₃Ti" only (gas-free); two Ti sizes/loadings; quantify remnants, rims and particle-to-particle variability; one in-kind LPBF comparison. Stop rule: if Ti fouls the sonotrode, switch to supplier-coated powder.
3-year: inside-droplet Ti/C or Ti/B vs coated vs blended; time-resolved diagnostics; partial AlN shells (>80% AlN after 1 h at 530 °C, but agglomerated).
Atomizer: ~100 g Al-rich droplets. It cannot plate shells, place precursors per droplet, nitride, or resolve sub-millisecond order.

### 8. Groups and funding
- Groups: SJTU (Haowei/Hongze Wang); Central South (Hailin Yang) with Brunel (Shouxun Ji); Carlos III (Sandoval, Tsipas) with Casati/Lupi; Michigan (Shahani, Taub); Northwestern (Dunand); Queensland (Rogers, Dargusch); Johns Hopkins (Weihs).
- DOE BES W-7405-Eng-82 (Anderson/Foley).
- ONR N00014-07-1-0740 and DOE FG02-97ER62443 (Trenkle).
- ONR LIFT N00014-14-2-002 (Reese).
- **DEVCOM ARL W911NF-19-2-0092 (Glerum/Dunand).**
- ARO DAAL03-92-G-0181 (1994 MoSi₂ review, historical). No current AFOSR or ARO award found.

### 9. Top papers
1. Itin & Naiborodenko 1977, 10.1007/bf00793778
2. Yi, Petric & Moore 1992, 10.1007/bf01165971
3. Anderson & Foley 2001, 10.1002/sia.1087
4. Knepper et al. 2009, 10.1063/1.3087490
5. Trenkle et al. 2010, 10.1063/1.3428471
6. Reese et al. 2020, 10.1007/s11661-020-05786-1
7. Glerum et al. 2020, 10.1016/j.addma.2020.101461
8. Lupi et al. 2026, 10.1016/j.jallcom.2026.187976

### 10. Edison's verdict
The claim that reactive Al composites cannot be made dense and printable "is false". Many "in-situ" LPBF composites had their reinforcement made before atomization. What is open is predicting pathway, bonding and defects from particle architecture, and whether furnace or nanolaminate rules transfer to LPBF.
Surprises:
- Lupi 2026 already built a reactive TiB₂-forming LPBF powder.
- ARL already funds reactive-blend LPBF.
- Faster heating is not denser.
- Aluminide products are out of range, so "reactive sintering of metals" here means Al-matrix in-situ composites.

### 11. Claims flagged uncertain/inferred or shaky
- Edison flagged: the 1967 date rests on a 2008 retrospective DOI.
- Edison flagged: Lupi 2026 full text unchecked; questions A–B are hypotheses; Army payoffs are inference.
- My flag: Lupi's DOI is absent from the reference list. It is sourced via an "Unknown journal" 2026 Sandoval Vargas document.
- My flag: "N00014-14-2-002" looks truncated.
- My flag: Tiberghien infiltrated steel fibres, not powder.

---

## 06: Oxide films and interstitials (`06-oxide-films-and-interstitials.md`, task 8d4ab6aa)

### 1. Challenge
"Can droplet atmosphere and thermal history select the *chemistry, topology, and subsequent fate* of a reactive-metal powder skin—rather than merely minimize its oxygen content?"

### 2. Age and history
About 80 years.
- 1946 Irmann SAP (no DOI verified); Gregory & Grant 1954, 10.1007/BF03398006; Sherby 1962, 10.1016/0001-6160(62)90058-5 (SAP mechanism unsettled).
- 1993 Campbell entrainment defects, 10.1051/jp4:19937135; 2006 Dispinar & Campbell bifilm index, 10.1179/136404606225023300.
- 1999 Lumley, Sercombe & Schaffer, Mg-assisted Al sintering, 10.1007/s11661-999-0335-y.
- 2006 Schaffer et al., sintering atmosphere, 10.1016/j.actamat.2005.08.032.
- 2016 El-Sayed bubble proxy, 10.1371/journal.pone.0160633.
- 2019 Date & Iwaoka, air-atomized Mg, 10.2497/jjspm.66.485; 2019 Leung et al., Invar, 10.1016/j.actamat.2018.12.027.
- 2020 Lienhard et al., Al skins, 10.1016/j.actamat.2020.07.011.

### 3. Why still open
Oxide formation is "not the mystery". The barrier is coupled segregation kinetics, droplet heat transfer and post-collection hydration, while O₂, water, size and cooling co-vary. Measurement gap: SEM/EDS and XRD cannot resolve a ~5 nm film or separate surface from interstitial oxygen.
- Gas-atomized Al skin: ~5–6 nm, amorphous. Four days at 95% RH took it toward 8 nm with OH.
- Air-atomized Mg skins: 50–70 nm (Mg–Zn–Y), ~130 nm (AZX912), on 100–500 μm particles.
- AlN shells "up to approximately 3 μm" with slow cooling impeded bonding.
- Humidity raised Al's critical adhesion velocity by >125 m s⁻¹ (~14%).
- Engineered ~5 nm MgO (8 vol%): ~690 MPa at RT and 200 MPa at 500 °C.

### 4. Settled vs contested
Settled: exposure-dependent passivation; humidity alters bonding; atmosphere alters sintering; oxide pores start fatigue cracks.
Reuse need not degrade parts:
- AlSi7Mg: part oxygen ~doubled and Mg fell 7.8%, but properties "changed minimally".
- Ti–6Al–4V: 175 cycles raised part oxygen 25.1%, still within specification.

Contested:
- Pore origin: bifilm vs hydrogen supersaturation vs shrinkage vs keyhole vs lack of fusion.
- Melt flow: oxide-reversed Marangoni (shown only in Invar, ~3430 vs 570 ppm O) vs recoil pressure and keyholing.
- Skin role: blocking shell vs crack-like folded film vs strengthening dispersion.

### 5. What a solution unlocks
Inference: wider Al–Mg and later Al–Li composition windows and longer qualified reuse. It would separate low-oxygen powders for fusion from deliberately oxidized dispersoid precursors. Army/DoD: fatigue-critical lightweight parts and field repair. Documented Army link: ARL/ARO-funded native-oxide impact-bonding work.

### 6. Feedstock lever
Before collection: alloying, chamber gas with measured O₂/H₂O, flight time, size cut and inert storage. These set oxide identity, continuity and hydration susceptibility. A laser cannot rewrite the droplet's reaction path or remove oxygen locked as ceramic. Inference: a 5 nm Al₂O₃ shell on a 30 μm particle ≈ 670 ppm O.

### 7. Mechanism questions for this lab
- **A.** Is the skin made in flight or after collection? Decisive: inert-transferred powders by FIB-STEM/EELS, XPS and O/H fusion, with logged O₂/dew point. Falsified if differences vanish after identical storage.
- **B.** Does faster cooling suppress Mg/Ca surface segregation independent of oxygen dose? Decisive: per-particle depth profiles plus measured thermal histories. An Ar-to-He swap alone does not isolate cooling.
- **C.** At equal bulk O, do continuous vs discontinuous skins give different bonds or pores after fixed LPBF? Decisive: fracture origins, SEM/EBSD and nanoscale oxide mapping.

STIR: deliver "a reproducible precursor-state map", not a mechanism. Run replicated ~100 g Al/Al–Mg batches in Ar and He with matched size bins. Edison: listed tools alone "cannot decisively answer A or B" (go/no-go).
3-year: gas control, O/H, XPS and FIB-STEM; sacrificial vs passivating shells; GARS-style oxygen transfer from Al₂O₃ as a high-risk bet.
Atomizer: Al and Al–Mg only. No Ti, dialed cooling rate, known oxygen potential or HIP/SPS.

### 8. Groups and funding
- Groups: Lienhard/Schuh/Valdevit; Schaffer/Sercombe; Leung/Lee; Date/Iwaoka; Bai/He/Zhao; Anderson (Ames GARS); Warner/Ringer/Proust.
- **Hassani-Gangaraj 2019: ARL W911NF-15-2-0034, ARO ISN W911NF-18-2-0048,** DOE BES DE-SC0018091, ONR DURIP N00014-13-1-0676 (equipment).
- GARS: DOE Fossil Energy, DE-AC02-07CH11358 (Fe alloys).
- ONR N000142212712 is Inconel 718 work. No AFOSR award.

### 9. Top papers
1. Date & Iwaoka 2019, 10.2497/jjspm.66.485
2. Lienhard et al. 2020, 10.1016/j.actamat.2020.07.011
3. Schaffer et al. 2006, 10.1016/j.actamat.2005.08.032
4. MacAskill et al. 2010, 10.1016/j.jmatprotec.2010.08.018
5. Leung et al. 2019, 10.1016/j.actamat.2018.12.027
6. Qin et al. 2022, 10.1080/21663831.2022.2088252
7. Bai et al. 2024, 10.1038/s41563-024-01884-2
8. Warner, Ringer & Proust 2026, 10.1007/s40964-026-01699-4

### 10. Edison's verdict
Native oxides, bond blocking and oxide dispersions are not open discoveries. What is open is a transferable skin-to-outcome rule. Pitch "controlling the fate of intrinsically formed reaction layers", not "eliminating oxide" or "solving Campbell's bifilms".
Surprises:
- Reuse doubled oxygen without property loss.
- HIP lifted fatigue strength from 57.0 to 99.8 MPa "while oxides remained".
- The famous oxide-Marangoni result is Invar.
- GARS-like oxygen transfer is unshown for Al₂O₃.

### 11. Claims flagged uncertain/inferred or shaky
- Edison flagged: the Campbell 1993, Lumley and Dispinar originals were not read in full.
- Edison flagged: the 670 ppm figure and any Al/Mg Marangoni reversal are inference.
- My flag: the Gregory & Grant DOI rests only on Sherby 1962.
- My flag: Date & Iwaoka's DOI is jjspm, but its reference lists *Materials Transactions* (2020).
- My flag: the GARS source is a 2011 thesis tagged "ArXiv" (10.2172/1048516).

---

## p3 precedent: scrap aluminum ultrasonic atomization (`p3-scrap-aluminum-ultrasonic-atomization.md`, task 35f0171b)

**Answer: partial.** Edison's text opens "No." but its short answer says: "Yes, scrap-derived, Fe-bearing aluminium has been gas-atomized into powder for laser powder-bed fusion (LPBF). But I could not verify a study that also compares the Fe-rich intermetallics *between powder particle-size fractions* or directly relates their changes to the powders' atomization cooling rates." No ultrasonic-atomized or cold-spray case was found.

**Closest precedents:**
- **Fracchia 2025, "New processes in aluminium alloys"** (no DOI; abstract only).
  - Feed: industrial AlSi9Cu3(Fe) internal scrap and ingot, gas-atomized; the scrap powder was printed by LPBF.
  - Result: high sphericity, good rheology, dense builds.
  - Missing: no Fe level, phases, cooling rate or size-resolved data.
- **Pereira 2022 PhD thesis** (no DOI).
  - Feed: Al–7Si–0.7Mg–2.8Fe made from pure elements (not scrap), gas-atomized, sieved into six fractions; the 20–75 µm cut (d50 = 40 µm) was printed.
  - Result: the powder held plate-like β-Al5FeSi, α-Al8Fe2Si and θ-Al9FeSi3. LPBF refined plates from tens of µm to ~1 × 0.5 µm.
  - Missing: no comparison across size fractions.
- **Juarez-Islas, Zhou & Lavernia 1999, 10.1023/a:1004509022619.**
  - Feed: lab-made Al–3.23Fe and Al–7.01Fe, N₂ gas-atomized.
  - Result: from 128 to 41 µm, cooling rates rose from 9.2×10³ to 4.0×10⁴ K/s (Al–3Fe). They were calculated from dendrite arm spacing.
  - Phases: Al₃Fe and Al₆Fe eutectic; more Fe in α-Al at small sizes (2.21 wt% at 90 µm vs 2.56 wt% at 33 µm).
  - Missing: not scrap; not AM or cold spray.
- **Lead:** Monti et al. 2025, scrap-made Al-5Cu-3Ti-1Cr-1Fe LPBF powder, 10.1016/j.susmat.2025.e01606. Text not obtained.

**What remains undone:**
- Recycled high-Fe Al atomized (gas or ultrasonic) into AM or cold-spray powder.
- Fe-intermetallics resolved across sieve sizes or measured cooling rates, then traced into printed parts.
- Any ultrasonic-atomization version.

Edison's caveat: "unverified—not proven never to have been published." Read Monti 2025 first.


## Digests C: Edison results 07, 08, 09 and precedent p4

Source: `funding/aro-jacob-marx/jacob-marx-aro/feedstock-challenges/edison/results/` (Edison PaperQA3 answers, 2026-10-06). Numbers are quoted as Edison gives them. "Ref-list" means the DOI appears in Edison's reference list; DOIs that appear only in the answer text are flagged in section 11.

---

## 07: Retaining rapidly solidified metastable structures in bulk parts

### 1. Challenge
Predict which phase each droplet of a given alloy and feedstock preparation selects, then make a bonded, damage-tolerant part that keeps a specified fraction and length scale of that phase. Edison splits this into three problems: phase creation, phase survival and interparticle bonding.

### 2. Age and history
- 1960: Klement, Willens and Duwez, Au–Si glass (10.1038/187869b0). 1984: Shechtman, Blech, Gratias and Cahn, icosahedral Al–Mn (10.1103/PhysRevLett.53.1951).
- 1980s Al–Fe–V–Si powder metallurgy. Perepezko, LeBeau, Mueller and Hildeman (1986) studied undercooled Al powders (10.1520/STP33026S), and Mueller and Perepezko (1987) studied Al undercooling (10.1007/BF02668565). Alloys of that era reached ~50 nm Al₁₂(Fe,V)₃Si dispersoids and 25–30 MPa√m, with no strength loss after 1,000 h at 425 °C.
- 1994: the Jacobson and McKittrick review named consolidation the hardest step: oxide-bound water causes voids, and heavy deformation is needed to break oxide skins (10.1016/0927-796X(94)90022-1).
- Later landmarks: Perepezko 2002, droplets vs atomization; Todd 2004, sieved Al–Fe–Cr–Ti, extruded; Kalay 2008 (Ames), Al–Sm by size; Martin and Pollock 2017, nanoparticle-seeded printable 7075/6061. DOIs are in section 9. Edison counts "more than four decades of systematic powder work."

### 3. Why still open
The barrier is coupled kinetic, interfacial and transport competition, plus a measurement gap. Droplet diameter sets heat extraction and the odds that a droplet contains a potent nucleant. It does not fix nucleation temperature, recalescence, interface velocity or later solid-state change. Perepezko 2002 numbers:
- Isolated droplets undercool by 0.3–0.4 × the absolute melting temperature.
- Al maxima were 160 K at 20 K min⁻¹, 175 K at 500 K s⁻¹ and 195 K at 10⁴–10⁵ K s⁻¹.
- One Al droplet refrozen 845 times showed shifting nucleant activity at a fixed size.

### 4. Settled vs contested
**Settled:**
- Smaller particles often reach different phases.
- Nucleants govern when droplets freeze.
- Oxide and thermal exposure limit consolidation.
- Quasicrystalline (QC) Al composites have been consolidated.
- XRD cannot give per-droplet phase amounts. HRTEM found nanoscale fcc-Al in "amorphous-looking" Al–Sm (10.1016/j.jnoncrysol.2010.05.005).

**Contested:**
- (i) Nucleant statistics vs heat transfer and growth time as the cause of size effects.
- (ii) "First nucleation wins" vs competitive growth, recalescence and later decomposition (Jones 1995, 10.2355/isijinternational.35.751).
- (iii) In fast sintering: Joule heating plus pressure vs contact-localized or nonthermal field effects.

### 5. What a solution unlocks
A map from composition, particle size, nucleant and thermal history to phase and survival, giving heat-, wear- and crack-resistant Al feedstocks. Edison calls the DoD uses "application hypotheses": lighter thermal-management and moderately hot structural hardware, repairable Al parts, and powders for alloys that are hard to print. Historical programs targeted wheel, airframe and missile parts, and ARL has studied rapidly solidified Al for cold-spray repair. Thrust 1 is the primary fit; Thrust 2 supports it.

### 6. Feedstock lever
Before consolidation, the lab can set:
- melt composition and low-solubility solutes
- nucleant identity, abundance and placement
- superheat and oxygen exposure
- sorting by measured size and chemistry

No cold-spray or consolidation setting can rescue a droplet that already froze as a coarse competing phase. LPBF remelts the powder, so inherited QCs may vanish, but feedstock nucleants still steer the next solidification. Martin 2017 is prior art for that route.

### 7. Lab program
- **Q A, nucleant or thermal size?** At fixed chemistry, sonotrode setting and measured diameter, does changing the nucleant condition shift the fraction of droplets that hold the target phase? *Decisive:* phase labels for individually sectioned, size-matched droplets, surface and inclusion maps, and predeclared binomial confidence intervals.
- **Q B, initial selection or later transformation?** Does the size threshold move after a subsolidus anneal? *Decisive:* paired as-atomized and annealed XRD ratios, plus particle-by-particle SEM.
- **Q C, survival or bonding?** (Follow-on, with a cold-spray partner.) The same indexed powder lots before and after deposition, comparing phase fraction with deposition efficiency, porosity and tensile results.
- **STIR (9 months):**
  - Months 1–2: control alloy. Use Al–Fe–Cr–Ti only if the full charge melts below ~1300 °C; otherwise Al–Si.
  - Months 3–5: replicated ~100 g batches varying superheat, atmosphere or feed; sieved bins; SEM/EDS, XRD and EBSD.
  - Months 6–7: sectioning, plus a subsolidus exposure.
  - Months 8–9: a hierarchical binomial phase-vs-diameter model, with negative results published.
  - No claims of absolute undercooling, critical cooling rate, fully amorphous Al or an optimal bulk part.
- **3-year:** droplet-flight imaging and thermometry; collaborations for single-droplet or fast calorimetry and TEM; models fitted and tested on held-out compositions; cold spray, field-assisted sintering and LPBF compared; and a test of whether the model predicts the phase probability of a second Al alloy at a prespecified diameter.
- **Atomizer:** it makes sized Al/Mg/Cu droplets. It is not an in-flight thermometer, a field source, a cold-spray gun, a press or an SPS. High-melting elements may enter through a low-liquidus master alloy if dissolution is shown. "Narrow" sizing is not monodisperse: d ∝ f⁻²ᐟ³, and water data give 35–55 µm at 20 kHz and 10–25 µm at 70 kHz. With one fixed frequency, vary size by sieving.

### 8. Groups and funding
**Groups:** Aindow; Wolf, Bolfarini, Kiminami, Botta and Gargarella; Takata (Nagoya); Hryha (Chalmers); Hart, Taheri-Mousavi and Olson; Cote with ARL (cold spray); Anderson and Kramer (Ames).

**Funding:**
- ARL W911NF-15-2-0024 (Cote/Nardi F357 cold spray, 10.1007/s11666-020-01140-4).
- DOE BES DE-AC02-07CH11358 and DE-AC02-06CH11357 (Ames Al–Sm).
- Perepezko's ARPA-E DE-AR0001431 covers refractory AM, not this problem (10.2172/2397338).
- No ARO, ONR or AFOSR award verified.

### 9. Top papers
These are Edison's ten picks minus the 1960 and 1984 originals.
1. Perepezko 1994, nucleation in undercooled liquids, 10.1016/0921-5093(94)90527-4
2. Perepezko, Sebright, Höckel and Wilde 2002, 10.1016/S0921-5093(01)01430-7
3. Todd et al. 2004, 10.1016/j.msea.2003.10.209
4. Kalay, Chumbley and Anderson 2008, 10.1016/j.msea.2008.02.032
5. Martin et al. 2017, 10.1038/nature23894
6. Watson et al. 2017, cold-sprayed icosahedral Al, 10.1016/j.surfcoat.2017.05.049
7. Wang, Takata et al. 2022, LPBF Al–15Fe stability, 10.3390/ma15134497
8. Mehta, Nyborg, Frisk and Hryha 2022, Al–Mn–Cr–Zr at ~99.5% density, 10.1557/s43578-022-00533-1

### 10. Verdict and surprises
**Less open than the query framed it: bulk retention has already been done.** "Consolidation destroys what quenching creates" is contradicted:
- Todd's 25–50 µm extrusion gave ~500 MPa yield, 600 MPa UTS and 5–8% elongation, with the phases only partly surviving.
- Forged Al–Cr–Co–Mn–Zr reached 690 MPa with 6% elongation, and 400 MPa/10% at 315 °C.
- The 1980s alloys were technical successes that failed to deliver a whole-part advantage.

**Making a phase is not keeping it.** LPBF Al–15Fe fell from ~200 HV toward 100 HV after 500 °C. Cold spray is the first route to test for preservation, yet the QC-richest powder may deposit worst. HP-SPS needed 6 GPa. Extrusion and forging are the proven benchmark.

**Still open:** predictive per-droplet phase selection, carried through to a bonded part.

**Pitch:** "Can feedstock-controlled nucleation and measured droplet thermal histories predict a metastable phase-selection boundary—and can that boundary be transferred to a bonded part without sacrificing damage tolerance?" Avoid "first to consolidate QC Al" and "ultrasound makes single-size droplets", which are both contradicted, and "flash sintering preserves metastability", which is unshown.

### 11. Uncertain or shaky
- Some DOIs appear only in the answer text, not in Edison's reference list: Klement 1960 (original not retrieved), the 1986 STP, Mueller 1987, Watson 2017 ("recovered bibliographically") and Martin 2017 (cited via Heiland 2021).
- The 1980s property figures rest on Froes 1989 ("Unknown journal", no DOI) and Jacobson 1994. The 690/400 MPa figures are secondhand, via the Wolf 2021 review.
- Edison labels cost as an inferred reason for the 1980s commercial failure. It has no market data and cannot say AA8009 never sold.
- The droplet-size data are for water, not molten Al. Whether Al–Fe–Cr–Ti melts under 1300 °C is unverified.
- Some sources are weak: a 2026 Sn–58Bi Research Square preprint for atomizer capability, a 2009 thesis for cold-sprayed QC, and a 5-citation HP-SPS paper.

---

## 08: The feedstock bottleneck for composition-variable AM alloy discovery

### 1. Challenge
When does quickly made, small-batch or in-situ-alloyed feedstock preserve composition, particle-scale structure and print response well enough to predict production powder? And can its initial material state be engineered to make a composition printable?

### 2. Age and history
Edison gives no single "first recognized" date.
- **≥2003:** Collins et al., laser-deposited graded Ti–V and Ti–Mo (no DOI given).
- **2014:** Hofmann et al. (NASA/JPL), Ti-6Al-4V-to-V gradient in 35 composition steps, 195 layers and ~585 minutes (10.1038/srep05357).
- **2015–2016:** Spierings et al. showed spreadability cannot be predicted from a bulk flow number (10.1007/s40964-015-0001-4).
- **2017:** Martin et al., nanoparticle-modified high-strength Al (10.1038/nature23894).
- **2018:** Anderson, White and Dehoff (Ames/ORNL) explicitly called for affordable small experimental batches (10.1016/j.cossms.2018.01.002).
- **2020:** Glerum, Kenel, Sun and Dunand, elemental Al–Sc–Zr blends reacting during LPBF (10.1016/j.addma.2020.101461).
- **2021–2026:**
  - 2021: Hinrichs (KIT), lab ultrasonic vs EIGA (10.3390/met11111723).
  - 2022: Grzelak, ultrasonic vs plasma-arc 316L (10.3390/ma15144938).
  - 2023: Monti, a new Al–Cu alloy (10.1016/j.matdes.2023.111907).
  - 2024: Jedynak, induction-ultrasonic Al–SiC (10.21741/9781644903131-17).
  - 2026: Taheri-Mousavi, Bayesian design, then ultrasonic powder, then LPBF (10.1002/adma.202509507).

### 3. Why still open
The barrier is a coupled thermodynamic–kinetic–transport–interfacial problem plus a measurement gap. Five things can each fail independently: the volatile-solute and liquidus limits, dissolution time, sonotrode oxide and wetting behavior, recoating, and a second, different LPBF thermal cycle. Results so far:
- Glerum: ~20–30 µm particles reacted, with Al–Zr interactions imaged within <1 ms.
- Hinrichs: >85% of particles by count fell between 40 and 80 µm.
- Monti: crack-free LPBF at 99.2% density.
- Grzelak (6 kg of each powder): UTS 613 vs 621 MPa and elongation 45.4% vs 36.0%, ultrasonic vs plasma-arc. The ultrasonic specimens used ~15% higher energy density.
- Tamura (NIMS): <53 µm yield of 77.85%, vs a conventional 10–30%.

### 4. Settled vs contested
**Settled:**
- Neither prealloying nor in-situ alloying is always necessary.
- Blends can segregate before printing (Nb accumulated despite 24 h of mixing).
- Flowability is not spreadability: AlSi10Mg is moisture-sensitive, fines-rich beds are dense but segregate, and spreading at ≤80 mm/s helped.

**Contested:**
- (i) What controls homogenization: liquid diffusion, melt-pool advection, particle dissolution or exothermic reaction? Glerum saw both mixing and reaction microjets.
- (ii) Do ultrasonic fines come from capillary-wave detachment or from cavitation and secondary breakup?
- (iii) Why does "unprintable" Al fail: solidification-path cracking, too few nucleants, surface optical or oxide effects, or volatile loss?

Representativeness is "conditional, not binary".

### 5. What a solution unlocks
Composition, rather than powder procurement, becomes the varied quantity. Edison labels the Army uses (weight-constrained vehicles, repair and sustainment, reproducible structural parts) as programmatic inference. Thrust 1 fits if feedstock chemistry changes nucleation; Thrust 2 fits if acoustic droplet formation or the interfaces are the mechanism. ARO precedent: W911NF-18-1-0129 funded Northwestern's ODS Ni work, where 0.5 wt.% Y₂O₃ cut the creep rate 8–10-fold at 800 °C (10.1002/adem.202200753).

### 6. Feedstock lever
- **Before droplets:** use a master alloy or precursor arrangement to shorten diffusion distance, set a reaction path, protect volatile elements or seed nuclei.
- **At the sonotrode:** superheat and residence time decide which inclusions enter the droplets and which solutes evaporate.
- **On the particles:** size classes and surface phases.

Laser tuning cannot restore evaporated Zn/Mg, reverse SiC loss or un-segregate a hopper (Edison labels this inference).

### 7. Lab program
- **Q A:** at matched chemistry and sieve window, does ultrasonic powder preserve the LPBF crack-density ranking seen in gas-atomized comparators? *Decisive:* bulk chemistry of feed, powder and part; per-particle SEM–EDS; identical partner tracks and coupons; crack and porosity counts; EBSD. A reversed ranking falsifies it.
- **Q B:** do hold time, superheat and precursor form, rather than nominal composition, decide whether additions survive homogeneously? *Decisive:* a mass balance across charge, residue, powder and oversize; before-and-after assay; sectioned-particle EDS.
- **Q C:** when do good spheres spread badly? *Decisive:* camera-imaged spreading at fixed blade, gap and speed, comparing bare-area fraction with satellite fraction.
- **STIR (9 months):**
  - Scope: three to five predeclared Al–Cu compositions plus an Al–Si control.
  - Design: replicate ~100 g charges, crossing composition with one mixing variable (master alloy vs elemental charge, or hold time).
  - Months 6–8: print a small subset at fixed partner settings.
  - Month 9: repeat a held-out condition.
  - Go/no-go: at least two repeated usable lots.
  - Do not assume access to ICP/LECO, plasma, a coating line or paid atomization.
- **3-year:** an Al–Cu–Mg/Zn or inoculant grid once volatile losses are measured, benchmarked against a commissioned gas-atomized reference of the same chemistry, with Bayesian model discrimination.
- **Atomizer:** it can run Al/Mg/Cu trials one composition at a time. It cannot run steel, Ni, Ti, C103 or Mo–Si–Ti, nor reproduce the arc-based 316L/AlSi12 results. Induction runs have shown clogging, oversize drops and reinforcement and volatile losses.

### 8. Groups and funding
**Groups:**
- Tamura, Osada, Kawagishi and Tsuda (NIMS; Japan SIP).
- Taheri-Mousavi, Hart and Olson, with Paderborn and AMAZEMET.
- Kauffmann and Heilmaier (KIT) with GfE.
- Jedynak, Härtel and Choma (AMAZEMET/Warsaw and Brandenburg).
- Dunand and Kenel (Northwestern).
- Wei Xiong.
- Plotkowski and Dehoff (ORNL).

**Funding:**
- ARO W911NF-18-1-0129 (Northwestern ODS Ni).
- DOE/NETL DE-FE0031637 (Xiong).
- DOE AMO CRADA NFE-20-08161 (ORNL DuAlumin-3D, 10.2172/2301648).
- ARL support to Zhaoxuan Ge, which is not an ARO award.
- No ONR or AFOSR award found.

### 9. Top papers
1. Anderson, White and Dehoff 2018, 10.1016/j.cossms.2018.01.002
2. Glerum et al. 2020, 10.1016/j.addma.2020.101461
3. Cordova et al. 2020, spreading vs moisture, 10.1016/j.addma.2020.101082
4. Tamura et al. 2021, 10.1016/j.matdes.2020.109290
5. Hinrichs et al. 2021, 10.3390/met11111723
6. Grzelak et al. 2022, 10.3390/ma15144938
7. Jedynak et al. 2024, 10.21741/9781644903131-17
8. Taheri-Mousavi et al. 2026, 10.1002/adma.202509507 (preprint 10.48550/arXiv.2406.17457)

### 10. Verdict and surprises
**"Less open than it sounds."** Small-batch ultrasonic atomization, gradient libraries and Bayesian optimization of powder production all exist:
- Tamura's NIMS loop optimized gas atomization with six runs.
- Taheri-Mousavi, Hart and Olson, working with AMAZEMET, have already done Bayesian/CALPHAD design, screened nine induction-melted, laser-scanned buttons, made ultrasonic powder of one alloy, and printed it: 395 MPa after 400 °C for 8 h.
- An induction-ultrasonic run (the lab's configuration) reached nearly 50% mass-to-powder efficiency but kept only ~3.5% SiC vs 20 vol.% in the input.

**Still open:** representative, controllable transfer across composition and scale.

**Pitch:** "discover when and why rapidly prepared, composition-variable metal powders are predictive—and when deliberately engineered droplet/precursor interfaces make a previously crack-prone Al alloy printable." Novelty claims for ultrasonic atomization, BO or production-like validation "would not survive."

### 11. Uncertain or shaky
- "Tens of kilograms and months" is the user's premise, not an established figure.
- DOIs not in the reference list: Spierings, Monti 2023 and Martin 2017 (full text not recovered). Collins 2003 has no DOI.
- Monti's batch mass is unknown. Grzelak is confounded by laser energy and different input wires.
- The Jedynak SiC figures are in different units, so they are not a percentage-point loss. The paper is a 1-citation proceedings.
- Army relevance, the claim that laser tuning cannot fix it, and the 3-year design are labeled inference. The equipment specs are user-supplied.

---

## 09: Particle pushing vs engulfment by a solidification front

### 1. Challenge
Predict quantitatively, in a specified alloy and without fitting interfacial parameters after the fact, whether a particle of radius *a* meeting a front at measured local velocity *V* is engulfed, pushed or trapped interdendritically. That means finding whether a reproducible V꜀(a, alloy, particle chemistry, interface geometry, concentration, thermal history) exists, especially for nanoparticles.

### 2. Age and history
The problem is 62 years old as of October 2026.
- **1964:** Uhlmann, Chalmers and Jackson, the founding treatment (10.1063/1.1713142).
- **1971:** Bolling and Cissé (10.1016/0022-0248(71)90046-7).
- **1988–1995:** Stefanescu group models:
  - Shangguan, Ahuja and Stefanescu 1992 (10.1007/BF02801184).
  - Stefanescu et al. 1995, a coupled force–thermal model (10.2355/isijinternational.35.700).
  - Asthana and Tewari 1993 (10.1007/BF00367810).
- **2000–2007:**
  - Wilde and Perepezko 2000, levitated Cu/Ni–oxide (10.1016/S0921-5093(00)00705-X).
  - Garvin and Udaykumar 2005 (10.1016/j.jcrysgro.2004.10.058).
  - Garvin, Yang and Udaykumar 2007 (10.1016/j.ijheatmasstransfer.2006.12.022).
- **2012:** Xu, Chen, Choi and Li, nanoparticle capture (10.1088/0953-8984/24/25/255304).

### 3. Why still open
The barrier is joint parameter identification plus mechanism-resolved measurement, not equipment cost. The models need inputs that are hard to measure in metals: the high-temperature interfacial-energy difference (the largest uncertainty), the film interaction law, the viscosity in the gap, the conductivity contrast and solute transport. Opaque, fast metal fronts hide all of them. The evidence so far:
- **Transparent analogue:** in succinonitrile/SiC, particles were pushed at 9.2 µm/s and engulfed by 21 µm/s, against a model estimate of 18 µm/s.
- **Levitated metals (Wilde and Perepezko):** models gave ~10⁻⁵–5 × 10⁻² m/s, but dendritic incorporation ran three to five orders of magnitude faster.
- **Al–TiC (Shi 2019):** front speed rose from 16.98 to 36.96 µm/s, and to 39.05 µm/s with 1 wt% Ni. Viscosity rose 45%, the critical velocity fell 31%, and particles >~2 µm ended up inside grains.
- **X-ray tomography (Guo 2018, Mg–Zn–Al/SiC):** the ~100 µm/s threshold for ~40 nm SiC is an estimate. The nanoparticles were not imaged.

### 4. Settled vs contested
**Settled:** pushing, engulfment and interdendritic trapping all occur. Radius, viscosity, interface shape and alloy state all shift the outcome. Premelted-film repulsion plus viscous drag explains isolated particles.

**Contested** (for metal nanoparticles):
- film/disjoining pressure plus lubrication drag
- conductivity-driven front curvature
- solute and shrinkage feeding (Han 2022)
- collective particle buildup
- Brownian transport
- heterogeneous nucleation

A 2021 ODS simulation predicted ~55% of particles in grains, 30% in pores, 13% at the surface and 2% at grain boundaries. It was compared with microscopy only qualitatively.

### 5. What a solution unlocks
A map of capture probability against particle size, chemistry and front trajectory would allow uniform oxide or ceramic dispersions, controlled inoculation and less crack-prone AM feedstocks. Martin 2017 shows the lever matters, not that pushing is the mechanism. Edison labels the Army uses as inference: light Al/Mg structures, repair and distributed manufacture, and oxide-dispersed high-temperature parts. Thrust 1 is the primary fit, with Thrust 2 as the means. Do not promise ODS steel.

### 6. Feedstock lever
Before printing, the lab can choose particle chemistry and size, form particles in situ or disperse them before atomization, and set number density and agglomeration. The key distinction is particles **embedded inside** droplets versus **coated outside**:
- Embedded particles give each powder particle an internal nucleant inventory. Example: gas-atomized Al–Cu–Mg with 7.6 wt% TiB₂.
- Coated particles act at the surface. Example: decorated 6061/7075.

Laser settings cannot put missing nuclei inside every particle, while remelting can destroy a good dispersion (Edison labels this inference).

### 7. Lab program
**Caveat:** known droplet diameter does not imply known front velocity. Powder size is a natural gradient that changes several variables at once. *V* ≈ |dT/dt|/*G* holds only under a characterized directional gradient.
- **Q1:** does direct capture rise with droplet size and front speed, beyond small droplets simply having more boundaries? *Decisive:* particle location conditioned on particle radius, EBSD grain size and radial position; later, *V* at the encounter measured by synchronized high-speed imaging. A grain-size change alone falsifies nothing.
- **Q2:** at a fixed front history, does particle chemistry or thermal contrast shift the transition? *Decisive:* two stable reinforcements in the same matrix, with XRD/SEM–EDS and EBSD-correlated particle locations. Reaction or dissolution voids the test.
- **Q3:** does higher particle loading turn isolated capture into collective pushing or nucleation? *Decisive:* clustering, boundary enrichment and grain density across low loadings.
- **STIR (9 months):** one Al alloy with commercial, SEM-detectable particles from submicron to micron size, plus a particle-free control.
  - Replicate ~100 g batches; sieve into fractions.
  - Count particle locations by size and radial position. Unresolved nanoscale objects count as below detection, not zero.
  - Months 8–9: compare a size-only model, a size plus grain-geometry model, and a size plus particle-size and loading model.
- **3-year:** synchrotron radiography and tomography of thin Al samples or droplets in flight, TEM/STEM–EDS and interfacial-property data, then prospective prediction of capture.
- **Atomizer:** it can make ~100 g Al/Mg/Cu batches with a spread of droplet sizes. It cannot set the front velocity in each droplet, see particles in flight, guarantee the sonotrode does not filter particles out, or make ODS steel.

### 8. Groups and funding
**Groups:** Xiaochun Li; Qingyou Han; Enyu Guo and Peter Lee; Sylvain Deville; Bai-Xiang Xu and Bilal Gökce; Luo, Meier and Shi.

**Funding:**
- Shi–Meier–Luo 2019 acknowledges LIFT Melt R2-2, under an ONR contract (no award number given).
- Yang 2021 was funded by DFG.
- Chen 2017 was funded by Chinese NSF 51201099 and 51301108.
- No ARO, ARL, AFOSR or DOE award verified.

### 9. Top papers
1. Uhlmann, Chalmers and Jackson 1964, 10.1063/1.1713142
2. Shangguan, Ahuja and Stefanescu 1992, 10.1007/BF02801184
3. Stefanescu et al. 1995, 10.2355/isijinternational.35.700
4. Wilde and Perepezko 2000, 10.1016/S0921-5093(00)00705-X
5. Xu, Chen, Choi and Li 2012, 10.1088/0953-8984/24/25/255304
6. Chen et al. 2017, atomized Al–Cu–Mg/TiB₂, 10.3390/app7030250
7. Guo et al. 2018, 10.1016/j.actamat.2018.04.023
8. Shi, Meier and Luo 2019, 10.1007/s11661-019-05307-9

### 10. Verdict and surprises
**Capture is "substantially less open than the question's premise suggests"** as far as its existence and qualitative control go. What remains open is a parameter-measured nanoparticle capture law for rapidly freezing real alloys.

**The famous gap is a mismatch, not a failure.** Wilde and Perepezko's orders-of-magnitude gap compares dendritic entrapment with planar-front models, so it does not show that the models fail.

**Other surprises:**
- Tomography has not imaged nanoparticle capture in metals.
- An intragranular particle does not prove engulfment.
- Chen 2017 already sieved atomized nano-TiB₂ powder by size. Grain size was 2.88 µm at 63–75 µm vs 0.81 µm at ≤10 µm, but capture was not measured.

**Pitch:** "Can controlled precursor chemistry and droplet-scale freezing set a predictable, particle-size-resolved intragranular inventory in Al feedstock that persists through printing?"

### 11. Uncertain or shaky
- Some DOIs appear only in the answer text, not in Edison's reference list: Uhlmann, Bolling, Shangguan, Xu 2012 (full text not accessed) and Martin 2017.
- The Shi 2019 front velocities are assigned from a model, Guo's threshold is estimated, and Yang's percentages are simulated.
- Possible name conflation (digest note): "Xiaochun Li" is cited to Chen 2017, whose listed author is Xiaopeng Li.
- The central test design is labeled inference.

---

## p4 (precedent): Has pushing vs engulfment been measured against droplet size or cooling rate in atomized or levitated metal droplets?

### Answer: partial
The file opens with a stray "No.", but the body reads "**Yes, but only partly in the specific sense asked.**" Researchers have examined particle locations in size-classified atomized droplets, and have quantified engulfment in levitated droplets while varying undercooling and growth speed. Edison found no measured pushing-vs-engulfment fraction plotted against droplet diameter or a directly measured droplet cooling rate. All the evidence comes from where particles end up after solidification; no study imaged a particle meeting the front.

### Closest precedents
- **Chen et al. 2017** (10.3390/app7030250):
  - Material: gas-atomized Al–3.8Cu–1.3Mg containing mostly sub-100-nm TiB₂, sieved into 63–75, 45–53, 10–26 and ≤10 µm fractions.
  - Found: TiB₂ both inside α-Al grains and at grain boundaries. EBSD on 50 and 10 µm powders gave orientation-relationship counts (OR1 in 24/26 vs 27/34 small intragranular particles).
  - Missing: no engulfed fraction per size bin, and no cooling-rate numbers.
- **Lierfeld et al. 2008** (authors include Herlach, Perepezko and Wilde; 10.1002/adem.200700357):
  - Material: electromagnetically levitated Ni₉₈Ta₂–Ta₂O₅ droplets of ~6–7 mm, at undercoolings of ~5 and 70–84 K, with dendrite growth at ~0.1–4 m s⁻¹.
  - Found: ~30% engulfed in reduced gravity vs 5% at 1 g, and ~200 nm particles engulfed in reduced gravity. Engulfment showed no strong change across that speed range; the authors judged convection more influential.
  - Missing: high-speed video tracked the front, not the particles, and droplet size was fixed.
- **Kaftelen thesis** (no DOI):
  - Material: impulse-atomized Al–4Cu with TiC or ZrC; analyzed droplets of 354–466 µm, with cooling rates of 132–568 K s⁻¹ back-calculated from cell spacing.
  - Found: fine TiC sat mostly in interdendritic/cellular regions, and coarse carbides near the droplet periphery. ZrC looked similar across sizes.
  - Missing: the results are qualitative only.
- **Misleading precedent: Srivatsan and Lavernia 1992** (10.1007/bf01133739):
  - What it did: calculated impact entrapment of 1, 3 and 5 µm SiC by droplets of d₁₆ = 30.4, d₅₀ = 86.0 and d₈₄ = 243.2 µm. The impact force was too low for entrapment at d₁₆ but sufficient at d₅₀ and d₈₄.
  - Why it doesn't count: this is impact entrapment during spray deposition, not front capture in a free-flying droplet.

### What remains undone
- A quantitative engulfed/pushed fraction across controlled droplet diameters, paired with droplet-specific measured cooling rates.
- Capture fractions for every size bin: Chen's data were never converted.
- In-situ imaging of particle–front encounters in metal droplets.
- Separating engulfment from interdendritic entrapment as a function of size.

Edison scopes this to the literature it located. Lierfeld's flat engulfment over 0.1–4 m s⁻¹ warns that faster fronts may not raise capture.


## Edison digests 10 to 13 (feedstock challenges, ARO Synthesis and Processing of Materials)

Source folder: `funding/aro-jacob-marx/jacob-marx-aro/feedstock-challenges/edison/results/`. Built only from each file's "## Answer" section; reference lists used only to resolve citations. Numbers are quoted as Edison gives them. "My note" marks my own observations, not Edison's.

---

## Digest 10: Dense ceramic and non-oxide feedstock (task 2a88665c)

### 1. Challenge
Make a shapable feedstock that predictably becomes a nearly fully dense, low-defect, compositionally controlled structural non-oxide ceramic (or deliberately specified composite) without applied pressure, much permanent secondary phase, or repeated repair cycles.

### 2. Age and history
Open "at least **70 years**". Alliegro, Coffin & Tinklepaugh 1956, pressure-sintered SiC (10.1111/j.1151-2916.1956.tb15609.x); Prochazka 1975, B/C pressureless SiC (10.1007/978-1-4684-3150-6_28); Greil 1995, active-filler pyrolysis (10.1111/j.1151-2916.1995.tb08404.x); Chen, Goto & Hirai 1996, ~50-nm SiC–B particles, **3.16 g cm⁻³** at **2273 K** with **1 mass% B and 2 mass% C** (10.1007/BF00367885); Friedel 2005, laser-cured PDC (10.1016/j.jeurceramsoc.2004.07.017); Eckel 2016, printed PDC (10.1126/science.aad2688); Kim & Kim 2019, **98.8%** at **1800 °C** with **9 wt% Al₂O₃–Y₂O₃–MgO–CaO** (10.2109/jcersj2.19024); Cramer (ORNL) 2021, binder-jet SiC–Si, **<2% porosity**, **517.6 ± 24.8 MPa** (10.1111/jace.17933); Lamm (ORNL) 2024, direct PBF of SiC, **1.23–1.38 g cm⁻³**, **43.39–48.13%** open porosity (10.1111/ijac.14707); Mor 2026, printed pressureless ZrB₂, ~**3.0%** porosity with **10 vol% MoSi₂** vs **5.5%** with **10 vol% SiC** (10.1038/s44334-026-00113-9).

### 3. Why still open
"Coupled mass transport and phase selection", "principally kinetic, interfacial, and transport-related"; "thermodynamically impossible to sinter" is wrong. Native oxide, particle size, carbon activity and additive distribution decide whether boundary transport starts before coarsening, gas evolution or pore isolation (Chen: density and hardness fell above **2323 K**). Every route trades something: oxide-aided SiC gives **98.8%, 347 MPa, 5.2 MPa·m¹ᐟ², 83 W m⁻¹ K⁻¹** but keeps boundary phases; Si infiltration chokes as new SiC seals pores; polymer conversion keeps **71.7 wt%** (AHPCS) or **52 wt%** (PDMS) of mass; direct laser processing leaves ~**12–13 wt% free Si** (phase separation, not just poor laser coupling).

### 4. Settled vs contested
Settled: B/C- or oxide-aided SiC densifies pressurelessly; pyrolysis makes pores; infiltration can leave free Si; density alone cannot identify mechanism.
Contested: (i) B/C works by oxide removal plus activated solid-state transport, a transient boundary liquid, or altered grain-boundary chemistry; (ii) Si fronts stop from poor initial wetting/connectivity or from reaction products choking pores; (iii) field-assisted gains are Joule heating at true temperature/pressure, or a separable nonthermal field effect.

### 5. What a solution unlocks
Complex wear/heat-resistant shapes without hot pressing: lighter tailored **SiC or B₄C armour**, nozzles, wear parts, high-heat-flux structures; ZrB₂/HfB₂ thermal protection (an AFOSR/NASA hypersonics centre cited). Edison: "application motivations", not qualification claims.

### 6. Feedstock lever
Size mixtures, coating continuity, oxide and carbon activity at individual contacts, placed sintering aids, precursor ceramic yield, post-conversion pore topology. Scan speed cannot redistribute boron, unblock an infiltration entrance or feed carbon to an isolated pore. Inference: pitch a transferable rule linking additive *placement* to conversion and pore connectivity, shown first on SiC.

### 7. Mechanism questions for this lab
- **A, placement vs chemistry:** at fixed total SiC/B/C and packing, does a conformal B/C precursor coating neck more uniformly than a blend? Decisive: partner-fired interrupted coupons; SEM/EDS maps, XRD, bulk vs open porosity (EDS weak for B, C; use combustion analysis or SIMS).
- **B, pore access vs carbon supply:** does thin-coated carbon lower free Si without sealing channels? Decisive: mass/geometry through pyrolysis and partner infiltration at two interrupted times, infiltration depth, XRD free Si, carbon-starved/overloaded controls.
- **C, architecture vs cracking:** at identical mass loss, does precursor placement shift first-crack onset? Decisive: camera-tracked dimensions in partner heat treatments.
- **STIR (A only):** OT-2 builds coated/blended/B-free/C-free matrices; camera/SEM green metrics; one partner firing; BO picks discriminating repeats. Gate: **no furnace, TGA, press, ceramic printer, or Si-infiltration service**; without written partner access it yields coating/drying mechanisms only.
- **3-year:** SiC then one B₄C or ZrB₂ transfer; temperature-matched pressureless vs SPS controls; deliverable a "predictive map of local reaction, accessible pore lifetime, and phase selection".
- **Atomizer:** only exploratory Al/Mg/Cu reactive metal–ceramic droplets (Al/B, Al/SiC) as an analogue; cannot melt SiC, B₄C, Si₃N₄, ZrB₂/HfB₂ or liquid Si.

### 8. Groups and funding
Cramer/Elliott, ORNL: DOE **DE-AC05-00OR22725**. Lamm/Katoh, ORNL: DOE ARPA-E, Fusion Energy Sciences. Kaufman/Rueschhoff (Air Force): **AFOSR 24RXCOR007**, **FA2394-23-C-B028**. Anasori/Nemani: **ONR N000142512103**. Mor/Sciti/Vinci: Italian Space Agency/MUR **2024-5-E.0**. No ARO/ARL ceramic-feedstock award verified.

### 9. Top papers
Prochazka 1975, 10.1007/978-1-4684-3150-6_28 · Greil 1995, 10.1111/j.1151-2916.1995.tb08404.x · Chen 1996, 10.1007/BF00367885 · Eckel 2016, 10.1126/science.aad2688 · Kim & Kim 2019, 10.2109/jcersj2.19024 · Cramer 2021, 10.1111/jace.17933 · Lamm 2024, 10.1111/ijac.14707 · Mor 2026, 10.1038/s44334-026-00113-9

### 10. Edison's verdict on how open the challenge really is
Less open than posed: dense pressureless SiC and dense printed Si–SiC are "**not** an unsolved problem"; "do not promise the first dense pressureless SiC print". Surprises: pressureless *printed* ZrB₂ already exists; thiol–ene SLA reached ~**97%-dense SiOC**; B₄C/MXene's **99%** needed **70 MPa** SPS. My note: the lab's instruments barely reach this problem.

### 11. Claims Edison flagged as uncertain/inferred or that look shaky
- Alliegro, Prochazka, Greil, Friedel, Eckel: full texts unverified.
- Cramer 2021 numbers come via a 2022 thesis (Gilmer, "Unknown journal").
- B/C SiC "**99%** at **2100 °C**", **290–335 MPa**: Research Square preprint.
- No historical reaction-bonded Si₃N₄ density verified.
- STIR plan, carbon-optimum shift, Al analogue: labeled inference.

---

## Digest 11: Fine and cohesive powders (task de730435)

### 1. Challenge
Predict and deliberately create an alloy-specific particle surface and contact network that gives thin, continuous layers without sacrificing meltability or part properties across batches, storage and recoaters (15–20 µm is "a conventional process-dependent rule of thumb, not a physical cutoff").

### 2. Age and history
First recognition undatable; "roughly decade-long *documented metal-AM investigation*". Spierings, Voegtlin, Bauer & Wegener (ETH/inspire) 2015/2016, flow qualification of 21 Fe/Ni powders (10.1007/s40964-015-0001-4); Mindt 2016, layer as first-order input (10.1007/s11661-016-3470-2); Haeri, Wang, Ghita & Sun 2017, spreading DEM (10.1016/j.powtec.2016.11.002); Muñiz-Lerma (McGill) 2018, Al moisture (10.3390/ma11122386); Meier, Weissbach, Weinberg, Wall & Hart (MIT–TUM) 2019 (10.1016/j.powtec.2018.11.072; 10.1016/j.jmatprotec.2018.10.037); He, Hassanpour & Bayly 2020, cohesive-layer regimes (10.1016/j.addma.2020.101685); Gärtner 2021, nanoparticle dry-coating (10.1016/j.powtec.2020.10.065); Weissbach 2025 preprint, oscillating roller spreads D50 = 15 µm Ti–6Al–4V (10.48550/arXiv.2504.18981).

### 3. Why still open
"Interfacial and measurement-related, not a thermodynamic impossibility." Bond number scales as **γ/(ρgd²)**, but Meier's fitted γ = **0.1 mJ m⁻²** is an effective parameter, not oxide chemistry (adhesion/weight **13 at approximately 34 µm**, **52 at approximately 17 µm**); bridges, charge, hydroxide, asperities and satellites are never measured together. Results: DEM cohesion cut packing from **nearly 60% to below 40%**; continuous layers at ~**2 × dmax** vs **3–4 × dmax** when cohesive. ~**13-nm SiO₂** cut angle of repose **30–50%** (**65° to 40°**), but over-mixing reagglomerated; SiO₂ on Ti–6Al–4V improved flow **33.3→32.5 s per 50 g** with **no statistically significant** change in printed porosity. Oscillation above **200 Hz** gave **50–60%** packing at a **110-µm** gap, but layers cracked. Recoaters cannot undo oxide, bulk oxygen or satellites.

### 4. Settled vs contested
Settled: adhesion dominates as size drops; nominal ≠ actual layer thickness; bulk flow ≠ layer mass; at **40% relative humidity** fine-rich AlSi7Mg flow went **16 to about 22 s within five minutes** (coarse ~**6 s**); satellites form by in-flight collisions.
Contested: (i) cohesion from asperity dispersion forces, humidity bridges, electrostatics or rolling interlock; (ii) whether fitted DEM γ transfers across humidity, substrate, recoater, alloy; (iii) substrate adhesion aids retention or recoater pickup; (iv) silica works by separation, chemistry or altered melting. Inference: much disagreement is unmeasured surface history.

### 5. What a solution unlocks
A composition–atomization–surface-state–contact-force–layer-quality relation: thinner layers where optics allow, usable irregular/recycled powder, defined feedstock for reactive sintering (prospective). Best ARO fit Thrust 2. Army: lightweight Al, repair, distributed manufacture; DEVCOM ARL–Northwestern agreements **W911NF-20-2-0292**, **W911NF-21-2-02199** are not ARO funding of this question.

### 6. Feedstock lever
Classify at fixed size distribution, strip satellites, control storage, decorate at measured loading; at atomization, melt composition, gas purity and flight collisions set surface enrichment, oxide and satellites. Inference: compare matched-size, matched-shape powders whose surface state differs only by atomization atmosphere/exposure, measured not presumed.

### 7. Mechanism questions for this lab
- **Q1 humidity vs size:** one sieved batch dry-stored, RH-exposed, re-dried; uncovered-area fraction and areal mass, collaborator surface chemistry. Recovery means reversible bridges; persistence, hydroxylation.
- **Q2 surface vs hidden satellites:** size-matched atomized batches; SEM satellite counts, AFM colloidal-probe pull-off distributions, XPS (collaborator). No difference rejects the mechanism.
- **Q3 decoration vs fusion:** none/low/high loading; layer variance plus partner-LPBF inclusions and pores.
- **STIR:** one Al–Si alloy; atomize repeats (fallback commercial powder; never promise D50 <15 µm); robot-arm blade spreading with camera coverage/streak metrics; fit competing Bond-number, humidity and satellite models on held-out batches. Proposed go/no-go: reproducible **≥10-percentage-point** gain in covered area at matched size and gap. Cameras cannot measure packing, oxide or adhesion.
- **3-year:** collaborator AFM, XPS/ToF-SIMS, X-ray areal-mass maps; predict withheld alloys and multilayer LPBF.
- **Atomizer:** ~100 g low-melting batches; "*not* an acoustic powder spreader"; water data (20 vs 70 kHz: **35–55** vs **10–25 µm**) is not a metal spec.

### 8. Groups and funding
MIT Hart/TUM Meier–Wall (2025: **DFG 414180263**, **ERC ExcelAM 101117579**; 2019: DOE/Honeywell **DE-NA-0002839**, Air Force contracts **FA8721-05-C-0002 and/or FA8702-15-D-0001**, not AFOSR grants); LLNL Elton–Wu–Troksa; Bremen Mädler–Uhlenwinkel; FAU Schmidt–Peukert; McGill Brochu; UBC Sinclair; UC3M; ORNL Lee–Simunovic (DOE AMO, 10.2172/1615799). No ARO/ONR/AFOSR award verified.

### 9. Top papers
Spierings 2016, 10.1007/s40964-015-0001-4 · Muñiz-Lerma 2018, 10.3390/ma11122386 · Meier 2019, 10.1016/j.powtec.2018.11.072 · Meier 2019, 10.1016/j.jmatprotec.2018.10.037 · He 2020, 10.1016/j.addma.2020.101685 · Gärtner 2021, 10.1016/j.powtec.2020.10.065 · Emminghaus 2022, 10.1007/s00170-022-09944-0 · Weissbach 2025, 10.48550/arXiv.2504.18981

### 10. Edison's verdict on how open the challenge really is
"Less open than a claim that 'sub-20-µm powder cannot be spread' suggests"; do not pitch "finding a way to spread powder below 20 µm". Pitch *surface state → contact-force distribution → layer mass → part metallurgy*. Surprises: better flow did not improve printed Ti–6Al–4V; better free flow can hurt layer retention; LLNL's electrostatic DEM missed levitation until revised.

### 11. Claims Edison flagged as uncertain/inferred or that look shaky
- Weissbach 2025 and Sinclair 2021 are preprints; Elton 2023, Drechsel 2024, Mindt 2016 full texts unread (no recoater numbers).
- Haeri 2017, He 2020 cited via secondary sources; Meier 2019 read as arXiv versions.
- UC3M DOI 10.1016/j.jmrt.2026.04.187 is in the text, but its reference entry has none.
- My note: **W911NF-21-2-02199** has a five-digit suffix; verify.
- Go/no-go threshold is Edison's proposal.

---

## Digest 12: Ultrasonic atomization open science (task d19499c6)

### 1. Challenge
Predict and control when a chemically evolving, possibly particle-bearing molten film detaches, and how its droplets acquire oxide, satellites, pores, segregation and microstructure before collection ("control the *state* of an atomized metal droplet, not merely its diameter").

### 2. Age and history
Faraday **1831**; Lang **1962**, d = 0.34λ (10.1121/1.1909020); Lierke & Grießhammer **1967** molten metal (no DOI verified), a "roughly **59-year** history". Rajan & Pandit 2001 (10.1016/S0041-624X(01)00054-3); Avvaru, Patil, Gogate & Pandit 2006, aqueous cavitation (10.1016/j.ultras.2005.09.003); Wisutmethangoon, Plookphol & Sungkhaphaitoon 2011, SAC305 (10.1016/j.powtec.2011.02.016); Żrodowski 2021, cold-crucible/arc-assisted, yield up to **60%** (10.3390/ma14102541); Priyadarshi, Mi, Lee, Eskin, Tzanakis 2024 synchrotron (10.1016/j.addma.2024.104033); Presz 2024 simulation (10.3390/ma17246109); Szostak-Staropiętka 2025 (10.3390/metrology5030039); NSF CBET-2534221 (2026, from the query).

### 3. Why still open
"Coupled interfacial kinetics and transport, aggravated by an observation gap." Al's oxide skin is a deformable solid whose rupture need not act like a σ change; film thickness, amplitude, heating and residence co-vary in an opaque, fast melt. SAC305 at **20 kHz**: median **143 to 130 µm** as melt **270→350 °C**; feed raised it **118→143 µm**; amplitude **60→90%** raised it **100→116 µm**. Plate displacement saturated near **2.8 µm** until an amplifier fix gave **8 µm**. Arc-assisted re-atomized 316L: **23–34 µm**, fewer pores, *more oxygen*. Thermal history "is not an untouched mystery", but no validated T(t) exists for small oxidizing droplets (Henein: two-color pyrometry unreliable).

### 4. Settled vs contested
Settled: clean liquids follow capillary-wave scaling; actual displacement and film supply matter; cavitation can occur; O₂ **20.9 to 1.8 vol%** made SAC305 spherical.
Contested: Faraday crest pinch-off vs near-surface cavitation collapse vs coupled action; whether oxidized apparent σ equals clean σ. Shared across gas/centrifugal/ultrasonic: oxide rupture vs fluid breakup; collisional satellites vs incomplete ligament separation; pore origin (dissolved gas, cavitation, shrinkage, oxide folds); in-flight segregation and phase selection; reinforcement retention.

### 5. What a solution unlocks
A map melt/skin/particle state → detachment → particle state: high-strength Al, reinforced or phase-structured powders, less oxidized surfaces. Thrust 2, plus Thrust 1 via undercooling, inoculation, metastable phases. Army: lighter load-bearing parts, repair feedstock (inference).

### 6. Feedstock lever
Melt chemistry, inoculant, oxide state, superheat; in-flight entrainment and nucleation path. A laser cannot remove a sealed oxide, restore volatilized solute or add missing inoculant. Reused AlSi10Mg oxide grew **4 nm virgin to 38 nm after 30 months**. Proposal: nucleants *inside* each particle rather than coated.

### 7. Mechanism questions for this lab
- **A, oxide threshold:** at fixed measured amplitude, feed and composition, does oxide exposure move the ejection/accumulation boundary? Decisive: chamber O₂ trace, calibrated high-speed film video, SEM cross-sections (XPS/TEM for nm oxide).
- **B, wave vs bubble:** do ejections lock to crest phase or occur as bubble-linked impulses? Decisive: phase-resolved imaging plus through-melt X-ray or acoustic sensing (unavailable; STIR tests wave predictions only).
- **C, multiphase retention:** does in-melt inoculant beat post-coating for particle uniformity and equiaxed fraction after LPBF? Decisive: powder SEM/EBSD then matched-print EBSD, cracks, porosity vs post-coated controls.
- **STIR:** near-eutectic Al–Si plus variant, ~**100 g** argon runs; randomized superheat × feed at fixed frequency; camera wetting/trajectories; SEM sphericity, satellites, pores; BO places replicates near an onset boundary. Deliverable: regime map, "falsified or retained clean-capillary baseline".
- **3-year:** synchrotron/acoustic wave–bubble statistics, XPS/TEM, emissivity-calibrated droplet T, one immiscible or semi-solid melt; pre-registered Lang/wave/cavitation/skin models.
- **Atomizer:** Al, Mg, Cu under ~1300 °C; cannot see buried cavitation, nm oxide or in-flight T(t); He vs Ar is coupled.

### 8. Groups and funding
Mi–Lee–Eskin–Tzanakis/Priyadarshi; Żrodowski–Choma/AMAZEMET; Yankin–Talamona (AlSi12); Presz–Szostak-Staropiętka; Henein; Hryha–Raza; Pollock–Martin/HRL. NSF CBET-2534221 unverified; no ARO/ARL/ONR/AFOSR/DOE award found.

### 9. Top papers
Lang 1962, 10.1121/1.1909020 · Avvaru 2006, 10.1016/j.ultras.2005.09.003 · Wisutmethangoon 2011, 10.1016/j.powtec.2011.02.016 · Priyadarshi 2024, 10.1016/j.addma.2024.104033 · Szostak-Staropiętka 2025, 10.3390/metrology5030039 · Özbilen 2000, 10.1023/A:1004505728950 · Raza 2021, 10.1016/j.matdes.2020.109358 · Martin 2017, 10.1038/nature23894

### 10. Edison's verdict on how open the challenge really is
Metal ultrasonic atomization "is established"; spherical printable powder is "**less open than it looks**". Only wave-vs-cavitation causation is ultrasonic-specific; the rest is general atomization science. Surprises: more amplitude gave *coarser* powder; generator setting ≠ plate motion; particle-bearing melts were already atomized (centrifugal Al/SiC, 10.1016/j.powtec.2007.07.045); Martin printed 7075/6061 with ~**1 vol% Zr-bearing nucleants**; AMAZEMET's results used arc modules the lab lacks.

### 11. Claims Edison flagged as uncertain/inferred or that look shaky
- Priyadarshi 2024 full text unavailable; no bubble numbers assigned.
- CBET-2534221 unverified; Lierke 1967 lacks a DOI.
- Özbilen 2000, Eslamian 2008 full texts inaccessible.
- SAC305 cavitation was inferred, not imaged.
- Ga skin rheology (10.1122/1.3236517) applied to Al is inference.
- **8 K/s** (6.5-mm samples) must not transfer to 50-µm droplets.

---

## Digest 13: Impurity-tolerant and scrap feedstock (task acf78aef)

### 1. Challenge
Whether a specified window of mixed-scrap compositions can be converted reproducibly into feedstock whose Fe-bearing constituents remain small, benign and mechanically useful **after consolidation or remelting**.

### 2. Age and history
"At least five decades for rapid-solidification approaches, and at least two decades for directly documented Fe-bearing casting-alloy studies", not a verified first date. Hughes & Jones (Sheffield) **1976 and 1977**, Al–Fe eutectic growth (DOIs unverified); Suwanpinij, Kitkamthorn, Diewwanit & Umeda 2003 (10.2320/matertrans.44.845); Das, Green & Kaufman 2007, recycle-friendly design (10.1007/s11837-007-0140-2); Liu, Cao & Chen 2012 (10.1007/s11663-012-9694-7); Martin/Pollock 2017, α-Al nucleants, not Fe phases (10.1038/nature23894); Cinkilic, Ridgeway, Yan & Luo 2019 (10.1007/s11661-019-05469-6); Santos, Jarfors & Dahle 2019 (10.1007/s11661-019-05343-5); Abul, Cochrane & Mullis 2022 (10.1016/j.jmst.2021.05.085); Raabe 2022 review (10.1016/j.pmatsci.2022.100947).

### 3. Why still open
"Coupled thermodynamics, nucleation kinetics, solute transport, and interfaces across two solidifications"; LPBF remelts the particle, and a needle section cannot distinguish β-Al₅FeSi from other plates. Selective Fe oxidation is thermodynamically hard. Al–2.85 wt% Fe drop tube: **850–53 μm** ↔ estimated **150–11,000 K s⁻¹**; Fe in α-Al **0.37→1.105 wt%**; hardness only **55.3→66.5 HV₀.₀₁**; fast droplets still held Al₁₃Fe₄. That eutectic formed at inferred **>20 mm s⁻¹**, ~**60 K**, where Al₆Fe was expected above ~**0.1 mm s⁻¹**. **250 ppm Sr** *enlarged* β and π under slow cooling. AFSD of scrap chips: **193 MPa**, **17.8%** vs **175–200 MPa**, **<1%** as cast.

### 4. Settled vs contested
Settled: phase, topology and size, not nominal Fe, set damage; faster cooling refines but need not remove the favored phase; Sr-alloy plates may be π, and T6 can turn π toward β; in AA6110 (**0.2, 0.3, and 0.5 wt% Fe**) Fe aids nucleation but ties up Si.
Contested: inoculants suppress β by selectively nucleating a rival Fe phase, by more α-Al grains, by oxide redistribution, or by less growth time; drop-tube Al₁₃Fe₄ persists by lower nucleation barrier or wrong growth-velocity selection; Fe strengthens via fine dispersions, or only refines grains while seeding cracks.

### 5. What a solution unlocks
Wider recycled content, less primary-Al dilution, locally made replacement-part feedstock. DoD: WPI/DEVCOM ARL/MolyWorks turned Army Ti armor scrap into **20–50 μm** cold-spray powder (deposition future work; OSD–LIFT **N00014-22-9-0014**, ARL oversight; 10.3390/ma17051122): "demonstrated interest", not qualification.

### 6. Feedstock lever
Blend sorted scrap, Fe/Mn/Si-control additions or inoculant, melt residence, droplet size, Ar vs He, coated vs uncoated. A laser cannot fix unknown chemistry or add missing nucleant. Inference: powder metastability alone is not an LPBF mechanism (remelting erases it); memory survives via inclusions, inoculants, chemistry, oxide. Cold spray preserves particle phases.

### 7. Mechanism questions for this lab
- **Q1 size or nucleation history?** At fixed Fe–Si–Mn, does smaller size switch the Fe phase or just shrink it? Decisive: size-fractionated SEM-EDS, phase-assigned EBSD, XRD, Ar vs He.
- **Q2 inoculation or matrix refinement?** Does a Mn-bearing master alloy shift Fe-phase identity independent of α-Al grain size? Decisive: matched-size EBSD contact maps; TEM outside-lab. Sr as negative control.
- **Q3 does droplet history survive remelting?** Decisive: paired powder-vs-part EBSD/XRD, crack/porosity, mini-tensile at matched size, oxygen, laser recipe.
- **STIR:** AA6061/6063 scrap plus Si-richer scrap; ~**100-g** Ar/He runs, scrap blend × atmosphere; blinded SEM/EBSD phase statistics; partner LPBF tracks only if powder suffices. Frequency is not a cooling-rate dial; OT-2 is "not a molten-metal doser".
- **3-year:** wider Fe–Si–Cu–Mn/Mg space, TEM/APT, cold spray vs LPBF to separate solid-particle from remelt memory; a valuable negative result is which scraps cooling alone cannot rescue.
- **Atomizer:** Al in Ar/He under ~1300 °C; no Ti (MolyWorks used a **240-kW plasma torch**), no absolute cooling rate.

### 8. Groups and funding
Raabe/Ponge/Pogatscher; Mullis/Cochrane/Abul (Leeds); Dahle/Jarfors/Santos; Luo/Cinkilic; Pollock/Martin; Yu/Yoder (AFSD); Cote/Tsaknopoulos/Sousa (WPI) with Pepi (ARL) and MolyWorks; Sadeghi/Barekar with Constellium. Only award: **OSD–LIFT N00014-22-9-0014** (an N00014 prefix is not ONR basic research). No ARO/ONR/AFOSR/DOE grant verified.

### 9. Top papers
Santos 2019, 10.1007/s11661-019-05343-5 · Abul 2022, 10.1016/j.jmst.2021.05.085 · Cinkilic 2019, 10.1007/s11661-019-05469-6 · Raabe 2022, 10.1016/j.pmatsci.2022.100947 · Martin 2017, 10.1038/nature23894 · Yoder 2023, 10.1016/j.addlet.2022.100108 · Judd 2024, 10.3390/ma17051122 · Monti 2025, 10.1016/j.susmat.2025.e01606

### 10. Edison's verdict on how open the challenge really is
Scrap powder and Fe-phase refinement "are **not** unsolved first demonstrations"; "'More cooling eliminates β-Al₅FeSi' is not a general law." Open: "controlled, composition-transferable impurity-phase engineering before—and verified after—consolidation". Surprises: scrap-derived Al LPBF powder exists (Monti 2025; Gobber 2025, 10.2497/jjspm.15c-t1-17); solid-state AFSD already tolerates impurities without powder; calling an atomized Al–Fe blend "reactive sintering" "would not answer Marx's challenge".

### 11. Claims Edison flagged as uncertain/inferred or that look shaky
- Cooling rates estimated; growth speeds inferred from spacing.
- Hughes & Jones DOIs unverified; Cinkilic, Raabe, Monti, Gobber full texts unread.
- AFSD, Das 2007 via a review; Al–4.1Fe–1.9Si via a thesis.
- 2026 water-atomized scrap (10.4314/njt.v45i2.1): **80.63% Al** vs **43.5%** oxygen bases inconsistent.
- Memory-channel argument is inference.


## E-00b digest: roadmaps, agency reports, Army needs (metal AM feedstock)

Source: `funding/aro-jacob-marx/jacob-marx-aro/feedstock-challenges/edison/results/00b-roadmaps-and-army-needs.md` (Edison, 2026-10-06). Quotes are Edison's words. Its wording column is headed "Approximate wording / description", so **nothing here is verbatim roadmap text**; check the originals before quoting.

### 1. Challenges

Fit is Edison's Section 4 classification.

| Challenge | Source (year) | Status (Edison) | Fit |
|---|---|---|---|
| Low yield of AM-size gas-atomized powder ("15–150 µm range") | Anderson, White & Dehoff 2018; Slotwinski & Garboczi (NIST) 2015 | Partly: better atomizers, CFD and closed-loop control help, but "economical, alloy-independent production of narrowly distributed powder remains unresolved" | 6.1 "if posed mechanistically"; nozzle tuning is 6.2 |
| Satellites, surface contamination | Anderson 2018 | Partly: "formation mechanisms and alloy-dependent surface evolution are not predictively controlled" | Same as above |
| Hollow particles, trapped-gas porosity | Anderson 2018; America Makes/ANSI 2017 | Partly: "no generally accepted detection limit, acceptance criterion, or universal suppression method exists" | Mechanism 6.1; detection standards 6.2 |
| Few qualified AM alloys; legacy alloys not designed for AM | Anderson 2018; Frazier 2014; Huang & Leu (NSF/ONR) 2014; America Makes 2017; DOE AMMT 2025 | Partly: AMMT 2025 "still reports far fewer compatible alloys than conventional manufacturing" | 6.1 as cross-composition design rules |
| Making "unprintable" 2xxx/7xxx Al and refractory alloys printable | Reviews, not roadmaps (Li 2026, Kvvssn 2025, Batistão 2026, Oropeza 2020) | Partly: crack-free 7075/2xxx via Zr-, TiC-, TiB₂-, Nb-, Si-modified feedstocks, but "solutions remain composition-specific" | 6.1 (core) |
| AM-specific powder metrology (spreadability, dynamic flow) | Slotwinski 2015; America Makes 2017 | Partly: ASTM F3049 methods "still lack AM-specific validation" | 6.2 |
| Powder reuse, blending, history | America Makes 2017; Slotwinski 2015 | Partly: no "universal, performance-based rule for allowable reuse" | 6.2 |
| ODS feedstock without >40 h mechanical alloying | Saptarshi 2022 (GARS); Wilms 2023 | Partly: GARS 14YWT is 99.8% dense, but dispersoids are "17–57 nm at about 1.7×10²⁰ m⁻³, versus conventional ODS targets near 1–5 nm and roughly 10²³ m⁻³" | 6.1 |
| Predictive process–structure–property links under AM thermal histories | DOE AMMT 2025; Huang & Leu 2014; NASEM 2019 | Open: AMMT 2025 still wants location-, machine- and batch-dependent prediction with "defensible uncertainty bounds" | Unclassified; databases are 6.2 |
| Robust expeditionary feedstock | Strieby 2024; Sanchez 2021 | Open: "stable feedstock stocks, environmental tolerance, field qualification ... remain deployment barriers" | 6.2/engineering |
| Scalable HEA, ODS, nanocomposite and FGM feedstock | DOE AMMT 2025 | Open: "Laboratory feasibility is established for selected systems" only | Scale-up 6.2; dispersion stability 6.1 |
| Controlling transformations, grains and defects through feedstock engineering | NASEM 2019; Anderson 2018; inoculant and reactive studies | Partly: "no transferable design framework that predicts precursor selection, reaction kinetics, dispersion, phase selection, and printability across broad alloy families" | 6.1, strongest |

### 2. Army / DEVCOM ARL needs and programs

- **Sciences of Extreme Materials ERP**: "focuses on materials for extreme environments, including nanocrystalline metals, armor ceramics, and high-rate deformation". **Uncited.**
- **ARL intramural**: Kristopher Darling, B. Chad Hornbuckle et al. work on nanocrystalline and powder-metallurgy routes, including "thermally stable Cu–Hf alloys, and cobalt-free WC–FeNiZr binders". The only source given is "ARL publications and technical-report bibliographic leads".
- **Expeditionary manufacturing**: needs "compact, stable feedstock stocks that tolerate austere conditions (temperature, humidity, motion)" from "a small material pool" (Strieby 2024, USMC-focused; Sanchez 2021). Edison's 6.1 hook: "reactive or compositionally architected powders that can produce high-performance structural alloys from simpler, more storable precursors".
- **Not found**: no ERP document, ARL AM paper, MURI topic or DARPA program is cited.

### 3. ARO and other DoD-funded work

| Award (as given) | Work | Edison's note |
|---|---|---|
| **ARO W911NF-14-1-0644** | Xiaochun Li, UCLA. Cao et al., *Sci. Adv.* 2019: bulk ultrafine/nanocrystalline metals via nanoparticles and slow cooling; DOI 10.1126/sciadv.aaw2398 | "the clearest directly verified ARO-funded example found in the target area". It is casting, not AM feedstock |
| **ARO W911NF-13-1-0450** | Haiyan Wang, 2014 TMS RF Mehl Medal Symposium; DTIC DOI 10.21236/AD1001061 | "symposium support, not a powder-feedstock research award" |
| "ARL intramural; no external award identified" | Darling, Hornbuckle | Attribution "requires confirmation" |
| "MURI-associated; not verified as ARO funding" | Maruyama, Hattrick-Simpers et al., autonomous experimentation for materials at extremes, *MRS Bull.* 47 (2022) 1154–1164; DOI 10.1557/s43577-022-00466-4 | Award "should be checked" |

Precedents with no DoD funding:

- GARS ODS (Iver Anderson, Ames Lab; Timothy Horn, NCSU): "DOE-associated; no ARO award found".
- Al 7075 nanoparticle wire (Li with Hofmann, JPL): "NASA-supported; not ARO for this paper".
- Reactive-CO₂ LPBF (Haines, Jägle): "No ARO award identified".

Edison found no ARO award for atomization, reactive sintering or ODS synthesis.

### 4. Edison's best 6.1 picks for ARL-BAA-0013

Edison's suggested anchor: "How can metallic feedstock be designed at the precursor-chemistry and particle-architecture level to control phase transformations and solidification across a range of alloy compositions, thereby making currently unprintable materials printable and enabling new reactive sintering routes for structural metals?"

1. **Feedstock chemistry and architecture that encode transformation pathways across alloy families** (both thrusts): "Strongest overarching white-paper theme."
2. **Predictive nanoparticle/inoculant feedstock design "across a range of compositions"** (Thrust 2, plus 1): "most directly answers the program manager's 'material we can't currently print' question."
3. **New reactive-sintering routes** from "elemental, intermetallic, oxide-bearing, hydride-bearing, or molecular precursors" (both thrusts): "Particularly well aligned" with the PM. Caveat: "Merely selecting a commercial sintering cycle would not be basic research."
4. **Reactive precursor dissolution and re-formation** (GARS ODS), plus the kinetics of in-situ oxide, nitride, boride, carbide or intermetallic formation (Thrusts 1 and 2).
5. **Also 6.1**:
   - metastable phases via reactive feedstock (a Thrust 1 "direct fit");
   - thermally stable nanoscale dispersions;
   - feedstock architecture as a cause of defects, which needs a framework "transferable among alloys".

Self-driving labs: "Not a stand-alone research topic; enabling tool".

### 5. Surprises and shaky claims

- **Coverage gaps**:
  - DARPA, ICME and the NIST 2013 roadmap get zero mentions. NIST appears only via Slotwinski & Garboczi 2015.
  - There is no TMS roadmap, AFRL report, MURI topic or NASEM AM or defense workshop.
  - The claim of "more than a decade of roadmaps" rests on about six documents.
- **NASEM 2019 support is generic** ("precise atomic- and microstructural control during synthesis and processing"). It never names feedstock printability.
- **Inconsistency**: the overarching challenge is "Partly solved" in the table but "Remains open despite alloy-specific partial solutions" in Section 7.
- **Thin Army evidence**: the ERP and Darling/Hornbuckle claims are unreferenced. The expeditionary need comes from Strieby (USMC-focused) and Sanchez, not from Army documents. The Maruyama DOI is not in the reference list.
- **Metadata oddities**:
  - The NASEM survey and the Wang report are labelled "ArXiv" but carry OSTI and DTIC DOIs.
  - America Makes, Huang & Leu, Strieby and Sanchez have no DOI.
  - Li 2026 and Batistão 2026 have 0–1 citations.
- **Useful findings**:
  - ARO's only verified technical award here is Li's; position the proposal relative to it.
  - The GARS gap is a quantifiable risk target (by my arithmetic, about 600x sparser than ODS targets).
  - Haines 2020: building in 100% CO₂ gave about 40 nm oxides and "about 20% higher high-temperature yield stress".
  - Edison never ties Thrust 2's named forces (ultrasonic, plasma, electromagnetic fields) to feedstock.

### 6. Key sources

1. Anderson, White & Dehoff 2018, *Curr. Opin. Solid State Mater. Sci.* 22:8-15. https://doi.org/10.1016/j.cossms.2018.01.002
2. Greene et al. 2019, decadal survey. https://doi.org/10.2172/1556101
3. America Makes & ANSI 2017, AM standardization roadmap (no DOI/URL given)
4. Slotwinski & Garboczi 2015, *JOM* 67:538-543. https://doi.org/10.1007/s11837-014-1290-7
5. Huang & Leu 2014, Frontiers of AM research and education (no DOI/URL given)
6. Li, Dehoff et al. 2025, AMMT 2025 Roadmap. https://doi.org/10.2172/3001694
7. Frazier 2014, *JMEP* 23:1917-1928. https://doi.org/10.1007/s11665-014-0958-z
8. Saptarshi et al. 2022, *JOM* 74:3303-3315. https://doi.org/10.1007/s11837-022-05418-6
9. Haines et al. 2020, *Addit. Manuf.* 33:101178. https://doi.org/10.1016/j.addma.2020.101178
10. Cao et al. 2019, *Sci. Adv.* (ARO W911NF-14-1-0644). https://doi.org/10.1126/sciadv.aaw2398
11. Oropeza et al. 2020, *J. Alloys Compd.* 834:154987. https://doi.org/10.1016/j.jallcom.2020.154987
12. Li et al. 2026, *Int. J. Extreme Manuf.* 8:052006. https://doi.org/10.1088/2631-7990/ae703c
13. Kvvssn et al. 2025, *Int. J. Adv. Manuf. Technol.* 137:4353-4399. https://doi.org/10.1007/s00170-025-15415-z
14. Batistão et al. 2026, *Prog. Addit. Manuf.* 11:9611-9632. https://doi.org/10.1007/s40964-026-01864-9
15. Strieby 2024, metal AM for USMC expeditionary employment (no DOI/URL given)


