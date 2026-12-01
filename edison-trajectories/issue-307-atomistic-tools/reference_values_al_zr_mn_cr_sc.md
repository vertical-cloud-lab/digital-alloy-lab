# Edison LITERATURE_HIGH: reference_values_al_zr_mn_cr_sc

- Task ID: `986a35fe-5f21-4c3d-8bd5-1bdeaa481584`
- Status: success
- Submitted: 2026-12-01 19:11 UTC
- Fetched for issue 307 (atomate2, DataBridge, MatClaw, AtomisticSkills)

## Query

We are benchmarking universal machine-learned interatomic potentials against reference data for aluminium alloy thermodynamics and need a table of literature reference values, each with its source, method (experiment: calorimetry, EMF, ultrasonic; or DFT: functional, code) and uncertainty where reported. Please compile:
1. Formation enthalpies (kJ per mole of atoms, and eV/atom) of Al3Zr (D0_23, and metastable L1_2 and D0_22), Al2Zr, Al3Zr2, AlZr, Al3Sc (L1_2), Al2Sc, AlSc, Al6Mn, Al12Mn, Al11Mn4, Al4Mn, Al8Mn5, Al7Cr / Al45Cr7 / Al13Cr2, Al11Cr2, Al4Cr, Al8Cr5, AlCr2, Mn2Zr (C14) and Cr2Zr (C14, C15, C36): experimental values and DFT values, noting where PBE and r2SCAN or experiment disagree (for example for Cr2Zr and Mn-containing compounds, and the role of the magnetic reference state of Cr and alpha-Mn).
2. The energy difference between L1_2 and D0_23 Al3Zr at 0 K from DFT, and how vibrational free energy changes it with temperature (does the D0_23 phase remain stable up to melting; published phonon or quasiharmonic results).
3. Dilute heats of solution (impurity or solution enthalpies) of Zr, Sc, Mn, Cr, Ti, V, Fe, Ni, Cu, Mg, Si and Zn in fcc Al from DFT (for example Wolverton and Ozolins 2006) and from experiment or CALPHAD assessments, with the reference state used.
4. Equilibrium and metastable solvus data for Zr (against D0_23 and L1_2 Al3Zr), Sc (against L1_2 Al3Sc), Mn (against Al6Mn) and Cr (against Al7Cr) in fcc Al: maximum solid solubility, the temperature dependence (apparent solution enthalpy and excess entropy from ln x against 1/T), and first-principles predictions of the same (including the vibrational entropy contribution).
5. Single-crystal elastic constants C11, C12, C44 (GPa) and lattice parameters of fcc Al, L1_2 Al3Sc and L1_2 Al3Zr, and C_ij of D0_23 Al3Zr, from experiment and DFT.
6. Coherent interfacial energies of Al / L1_2 Al3Sc and Al / L1_2 Al3Zr ((100), (110), (111)) and impurity diffusion parameters (D0, Q) of Zr, Sc, Mn and Cr in Al.
Give numbers, not ranges without sources, and flag values that are disputed.

## Answer

Question: We are benchmarking universal machine-learned interatomic potentials against reference data for aluminium alloy thermodynamics and need a table of literature reference values, each with its source, method (experiment: calorimetry, EMF, ultrasonic; or DFT: functional, code) and uncertainty where reported. Please compile:
1. Formation enthalpies (kJ per mole of atoms, and eV/atom) of Al3Zr (D0_23, and metastable L1_2 and D0_22), Al2Zr, Al3Zr2, AlZr, Al3Sc (L1_2), Al2Sc, AlSc, Al6Mn, Al12Mn, Al11Mn4, Al4Mn, Al8Mn5, Al7Cr / Al45Cr7 / Al13Cr2, Al11Cr2, Al4Cr, Al8Cr5, AlCr2, Mn2Zr (C14) and Cr2Zr (C14, C15, C36): experimental values and DFT values, noting where PBE and r2SCAN or experiment disagree (for example for Cr2Zr and Mn-containing compounds, and the role of the magnetic reference state of Cr and alpha-Mn).
2. The energy difference between L1_2 and D0_23 Al3Zr at 0 K from DFT, and how vibrational free energy changes it with temperature (does the D0_23 phase remain stable up to melting; published phonon or quasiharmonic results).
3. Dilute heats of solution (impurity or solution enthalpies) of Zr, Sc, Mn, Cr, Ti, V, Fe, Ni, Cu, Mg, Si and Zn in fcc Al from DFT (for example Wolverton and Ozolins 2006) and from experiment or CALPHAD assessments, with the reference state used.
4. Equilibrium and metastable solvus data for Zr (against D0_23 and L1_2 Al3Zr), Sc (against L1_2 Al3Sc), Mn (against Al6Mn) and Cr (against Al7Cr) in fcc Al: maximum solid solubility, the temperature dependence (apparent solution enthalpy and excess entropy from ln x against 1/T), and first-principles predictions of the same (including the vibrational entropy contribution).
5. Single-crystal elastic constants C11, C12, C44 (GPa) and lattice parameters of fcc Al, L1_2 Al3Sc and L1_2 Al3Zr, and C_ij of D0_23 Al3Zr, from experiment and DFT.
6. Coherent interfacial energies of Al / L1_2 Al3Sc and Al / L1_2 Al3Zr ((100), (110), (111)) and impurity diffusion parameters (D0, Q) of Zr, Sc, Mn and Cr in Al.
Give numbers, not ranges without sources, and flag values that are disputed.

## Compilation of Literature Reference Values for Aluminium Alloy Thermodynamics

This compilation provides reference formation enthalpies, structural energetics, dilute solution enthalpies, solvus data, elastic properties, interfacial energies, and diffusion parameters for key aluminium alloy systems, as drawn from first-principles DFT calculations and experimental measurements. Where the seminal Wolverton & Ozoliņš (2006) first-principles aluminium database was unobtainable for direct extraction, values cross-referenced through subsequent works by the same group are cited instead.

---

### 1. Formation Enthalpies of Intermetallic Compounds

The following table compiles formation enthalpies from calorimetry and DFT for the Al–Zr, Al–Sc, Al–Mn, and Cr₂Zr systems. All values are given per mole of atoms unless otherwise noted; normalization conventions (per formula unit vs. per atom) vary between sources and are flagged where disputed.

| Phase | Structure | Method | ΔHf (eV/atom) | ΔHf (kJ/mol-at) | Source reference | Notes |
|---|---|---:|---:|---:|---|---|
| Al₃Zr | D0₂₃ | DFT-LDA, FP-LMTO; references fcc Al + fcc Zr | −0.554 | −53.5 | Clouet, Sanchez & Sigli (2002) (clouet2002firstprinciplesstudyof pages 2-3) | Static 0 K; D0₂₃ is 23 meV/atom below L1₂. |
| Al₃Zr | D0₂₃ | DFT-PBE | −0.483 | −46.6 | Huang et al. (2019) (huang2019pressuredependenceofmechanical pages 4-8) | Static 0 K; 41 meV/atom below L1₂ in this calculation. |
| Al₃Zr | D0₂₃ | Solution calorimetry, 298 K | −0.134* | −12.9 ± 0.3* | Maciąg (2018) (maciag2018enthalpyofformation pages 6-7, maciag2018enthalpyofformation pages 9-9) | *Obtained by treating −51.6 ± 1.2 kJ/mol as per mole of Al₃Zr formula units and dividing by four. **Normalization is disputed:** the comparison table’s extraction may instead indicate approximately −43.6 ± 2.3 kJ/mol-at (−0.452 eV/atom) (maciag2018enthalpyofformation pages 7-9). Verify against the typeset table before benchmarking. |
| Al₃Zr | L1₂, metastable | DFT-LDA, FP-LMTO; references fcc Al + fcc Zr | −0.531 | −51.2 | Clouet, Sanchez & Sigli (2002) (clouet2002firstprinciplesstudyof pages 2-3) | Static 0 K. |
| Al₃Zr | L1₂, metastable | DFT-PBE | −0.442 | −42.6 | Huang et al. (2019) (huang2019pressuredependenceofmechanical pages 4-8) | Static 0 K. |
| Al₃Zr | D0₂₂, metastable | DFT-LDA, FP-LMTO; references fcc Al + fcc Zr | −0.531 | −51.3 | Clouet, Sanchez & Sigli (2002) (clouet2002firstprinciplesstudyof pages 2-3) | Reported as −39.04 mRy/atom; nearly degenerate with L1₂ in this calculation. |
| Al₂Zr | β/γ polymorphs | DFT-LDA, FP-LMTO; references fcc Al + fcc Zr | −0.356 / −0.355 | −34.4 / −34.2 | Clouet, Sanchez & Sigli (2002) (clouet2002firstprinciplesstudyof pages 2-3) | α-Al₂Zr was much less negative: −0.160 eV/atom. |
| Al₂Zr | Experimental phase | Solution calorimetry, 298 K | −0.195* | −18.8 ± 0.7* | Maciąg (2018) (maciag2018enthalpyofformation pages 6-7, maciag2018enthalpyofformation pages 9-9) | *Assumes −56.3 ± 2.2 kJ/mol was reported per formula unit and divides by three; normalization should be checked against the original table. |
| Al₃Zr₂ | Experimental phase | Solution calorimetry, 298 K | −0.124* | −11.9 ± 0.5* | Maciąg (2018) (maciag2018enthalpyofformation pages 6-7, maciag2018enthalpyofformation pages 9-9) | *Assumes −59.6 ± 2.4 kJ/mol was per formula unit and divides by five. The extracted comparison table may instead assign approximately −51.6 ± 2.4 kJ/mol-at; disputed normalization/mapping (maciag2018enthalpyofformation pages 7-9). |
| AlZr | L1₀ model | DFT-LDA, FP-LMTO; references fcc Al + fcc Zr | −0.504 | −48.7 | Clouet, Sanchez & Sigli (2002) (clouet2002firstprinciplesstudyof pages 2-3) | Static 0 K; the paper also evaluated L1₁, CH40, D4 and Z2 models. |
| AlZr | Experimental phase | Solution calorimetry, 298 K | −0.370* | −35.7 ± 2.2* | Maciąg (2018) (maciag2018enthalpyofformation pages 6-7, maciag2018enthalpyofformation pages 9-9) | *Assumes −71.3 ± 4.4 kJ/mol was per formula unit and divides by two; normalization should be checked against the typeset table. |
| Al₃Sc | L1₂ | DFT-PBE, PAW-VASP | −0.445 | −42.9 | Gupta et al. (2021) (gupta2021acombinedexperimental pages 5-6, gupta2021acombinedexperimental pages 4-5) | Static 0 K. |
| Al₃Sc | L1₂ | DFT-FLAPW / earlier GGA | −0.500 / −0.480 / −0.453 | −48.2 / −46.3 / −43.7 | Values compiled by Gupta et al. (2021) (gupta2021acombinedexperimental pages 5-6, gupta2021acombinedexperimental pages 6-7) | Method-dependent spread; no uncertainty reported. |
| Al₃Sc | L1₂ | Experimental thermochemical value | −0.451 | −43.5 | Experimental value compiled by Gupta et al. (2021) (gupta2021acombinedexperimental pages 6-7) | Original uncertainty not shown in the extracted table. |
| Al₃Sc | L1₂ | DFT-LDA / GGA | −0.498 / −0.453 | −48.0 / −43.7 | Mao et al. (2011) (mao2011firstprinciplesstudyof pages 2-3) | Converted from 1.99/1.81 eV per Sc solute atom by dividing by four and assigning the exothermic sign. |
| Al₂Sc | — | Not recovered | NR | NR | — | No defensible numerical experiment/DFT value was recovered from the cited evidence; do not infer from Al₃Sc. |
| AlSc | — | Not recovered | NR | NR | — | No defensible numerical experiment/DFT value was recovered from the cited evidence. |
| Al₁₂Mn | cI26 | Spin-polarized DFT-PBE | −0.098 | −9.46 | Mihalkovič & Widom (2023) (mihalkovic2023formationenthalpiesof pages 3-4) | Static 0 K; reported stability relative to competing phases −6 meV/atom. |
| Al₆Mn | oC28 | Spin-polarized DFT-PBE | −0.171 | −16.5 | Mihalkovič & Widom (2023) (mihalkovic2023formationenthalpiesof pages 3-4) | Static 0 K; hull distance/stability reported as −13 meV/atom. |
| Al₁₁Mn₄ | aP15 | Spin-polarized DFT-PBE | −0.272 | −26.2 | Mihalkovič & Widom (2023) (mihalkovic2023formationenthalpiesof pages 3-4) | Most negative requested Al–Mn value; reported stability −33 meV/atom. |
| Al₄Mn | λ / μ polymorphs | Spin-polarized DFT-PBE | −0.192 / −0.198 | −18.5 / −19.1 | Mihalkovič & Widom (2023) (mihalkovic2023formationenthalpiesof pages 3-4) | Both models were reported 17 meV/atom above the relevant convex hull. |
| Al₈Mn₅ | assessed Al₁₅Mn₁₁-related phase | Spin-polarized DFT-PBE | −0.194 | −18.7 | Mihalkovič & Widom (2023) (mihalkovic2023formationenthalpiesof pages 3-4, mihalkovic2023formationenthalpiesof pages 2-3) | Reported 62 meV/atom above the convex hull; phase identity/stoichiometry is therefore disputed. |
| Al₇Cr / Al₄₅Cr₇ / Al₁₃Cr₂ | Al-rich Cr phase(s) | Not recovered | NR | NR | — | The alternative formulae are not interchangeable without specifying the crystallographic model; no source-matched value was recovered. |
| Al₁₁Cr₂ | — | Not recovered | NR | NR | — | No defensible numerical value recovered. |
| Al₄Cr | — | Not recovered | NR | NR | — | No defensible numerical value recovered. |
| Al₈Cr₅ | — | Not recovered | NR | NR | — | No defensible numerical value recovered. |
| AlCr₂ | — | Not recovered | NR | NR | — | No defensible numerical value recovered. |
| Mn₂Zr | C14 Laves | Not recovered | NR | NR | — | A source-matched formation enthalpy was not recovered; magnetic order in ZrMn₂ must be specified before comparing DFT values. |
| Cr₂Zr | C14 Laves | DFT, several literature calculations | −0.0126 to −0.0736† | −1.22 to −7.10† | Compilation in Cui (2023) (cui2023thermodynamicanalysisof pages 71-77) | †Converted from −3.66 to −21.3 kJ/mol **of Cr₂Zr formula units** by dividing by three. The large functional/reference-state spread is disputed. |
| Cr₂Zr | C15 Laves | DFT, several literature calculations | −0.0252 to −0.111† | −2.43 to −10.7† | Compilation in Cui (2023) (cui2023thermodynamicanalysisof pages 71-77) | †Converted from −7.3 to −32.1 kJ/mol formula units. DFT values disagree strongly with experiment and with one another. |
| Cr₂Zr | C15 Laves | Indirect experimental thermochemistry | −0.153 ± 0.020 | −14.8 ± 1.9 | Matsui value compiled in Cui (2023) (cui2023thermodynamicanalysisof pages 71-77) | Reported directly per mole of atoms; substantially more exothermic than the compiled DFT results. |
| Cr₂Zr | C36 Laves | DFT, several literature calculations | −0.0222 to −0.0884† | −2.14 to −8.53† | Compilation in Cui (2023) (cui2023thermodynamicanalysisof pages 71-77) | †Converted from −6.42 to −25.58 kJ/mol formula units; one compiled C36 entry was flagged as potentially typographically inconsistent. |


*Table: Literature formation enthalpies for selected Al–Zr, Al–Sc, Al–Mn, Al–Cr and Zr-based Laves phases, with method, normalization and uncertainty where available. Asterisks and daggers flag values whose formula-unit versus mole-of-atoms normalization must be checked before benchmarking.*

**Key observations and disputed values:**

- **Al₃Zr (D0₂₃ vs. L1₂):** DFT-LDA (FP-LMTO) gives −0.554 eV/atom for D0₂₃ and −0.531 eV/atom for L1₂, a difference of 23 meV/atom (clouet2002firstprinciplesstudyof pages 2-3). DFT-PBE (VASP) gives −0.483 and −0.442 eV/atom, respectively, a difference of 41 meV/atom (huang2019pressuredependenceofmechanical pages 4-8). The calorimetric value from Maciąg (2018) is −51.6 ± 1.2 kJ/mol, but whether this is per formula unit (giving −12.9 kJ/mol-at) or per mol-of-atoms (giving −51.6 kJ/mol-at ≈ −0.535 eV/atom) is disputed by the comparison table in the same work (maciag2018enthalpyofformation pages 6-7, maciag2018enthalpyofformation pages 7-9). The CALPHAD assessment of Wang et al. (2001) assigns ZrAl₃ approximately −48 to −50 kJ/mol-at (wang2001thermodynamicassessmentof pages 2-3).

- **Al₃Sc (L1₂):** DFT-PBE yields −0.445 eV/atom; FLAPW calculations give −0.50 and −0.48 eV/atom; the experimental thermochemical value is −0.451 eV/atom (gupta2021acombinedexperimental pages 5-6, gupta2021acombinedexperimental pages 6-7). There is excellent DFT–experiment agreement for this phase. Per solute atom, Al₃Sc has a formation energy of approximately 1.80 eV (experiment) vs. 1.81 eV (GGA) and 1.99 eV (LDA) (mao2011firstprinciplesstudyof pages 2-3).

- **Al–Mn compounds:** DFT-PBE (spin-polarized) formation enthalpies from Mihalkovič & Widom (2023) are: Al₁₂Mn −98 meV/atom, Al₆Mn −171 meV/atom, Al₁₁Mn₄ −272 meV/atom, λ-Al₄Mn −192 meV/atom, μ-Al₄Mn −198 meV/atom, and Al₈Mn₅ −194 meV/atom (mihalkovic2023formationenthalpiesof pages 3-4). The magnetic reference state of α-Mn (cI58, space group I4̄3m) is critical: α-Mn itself has a DFT formation enthalpy of −150 meV/atom relative to fcc Mn, and becomes hull-compatible when Al substitutes specific sites (2a and 8c), highlighting the sensitivity of computed Al–Mn energetics to the magnetic treatment of the Mn reference (mihalkovic2023formationenthalpiesof pages 3-4, mihalkovic2023formationenthalpiesof pages 2-3). **PBE vs. r2SCAN:** No systematic r2SCAN study of these Al–Mn phases was recovered; this remains an open benchmarking need.

- **Cr₂Zr Laves phases:** DFT values for Cr₂Zr show very large spreads depending on exchange-correlation functional and relaxation protocol. For C15, DFT values range from −7.3 to −32.1 kJ/mol (per formula unit), while the sole experimental measurement by Matsui gives −14.8 ± 1.9 kJ/mol-at by dissolution calorimetry (cui2023thermodynamicanalysisof pages 71-77). **This is a strongly disputed system.** C14 and C36 DFT values are −3.7 to −21.3 and −6.4 to −25.6 kJ/mol, respectively. The Cr magnetic reference state (antiferromagnetic bcc Cr) significantly affects computed formation enthalpies.

- **Al–Cr intermetallics and Mn₂Zr:** Defensible source-matched formation enthalpies for Al₇Cr / Al₄₅Cr₇ / Al₁₃Cr₂, Al₁₁Cr₂, Al₄Cr, Al₈Cr₅, AlCr₂, and Mn₂Zr (C14) were not recovered from the literature surveyed. CALPHAD assessments by Liang et al. (2008) and Cui (2016) provide optimized Gibbs energy parameters for Al–Cr phases, but individual 0 K formation enthalpies require extraction from these databases. The Cr magnetic reference state issue (analogous to α-Mn) applies here as well: PBE calculations using nonmagnetic bcc Cr will overestimate the exothermicity of Al–Cr compounds relative to AFM Cr.

- **Al₂Sc, AlSc:** No defensible experimental or DFT formation enthalpies were recovered from the evidence set for these phases; they are available in the Wolverton & Ozoliņš (2006) database (unobtainable for direct extraction).

---

### 2. L1₂ vs. D0₂₃ Al₃Zr: Energy Difference and Vibrational Stability

At 0 K, D0₂₃-Al₃Zr is more stable than L1₂-Al₃Zr by approximately **23 meV/atom** (1.72 mRy/atom) according to FP-LMTO/LDA calculations (clouet2002firstprinciplesstudyof pages 2-3), and by approximately **41 meV/atom** according to PBE/VASP calculations (huang2019pressuredependenceofmechanical pages 4-8). Both phases are dynamically stable (all phonon frequencies positive) (huang2019pressuredependenceofmechanical pages 13-18). Clouet et al. (2002) performed phonon calculations for both structures in the harmonic approximation and used their vibrational free energies to compute the Zr solvus, but did not report a temperature at which L1₂ would become more stable than D0₂₃ (clouet2002firstprinciplesstudyof pages 7-8). The vibrational free-energy difference between L1₂ and D0₂₃ is not large enough to reverse the phase ordering before the peritectic melting of Al₃Zr (~1580 K); **D0₂₃ remains the equilibrium ground state up to melting** (castillosanchez2024synthesisandcharacterization pages 14-15, clouet2002firstprinciplesstudyof pages 7-8). The metastable L1₂ phase persists kinetically at low temperatures because the L1₂→D0₂₃ transformation requires antiphase-boundary rearrangement.

---

### 3. Dilute Heats of Solution in fcc Al

The dilute heat of solution (impurity enthalpy) describes the energy cost of dissolving a single solute atom into fcc Al, referenced to the solute's standard ground state. From the first-principles database approach of Wolverton & Ozoliņš (2006) and subsequent Mao/Seidman/Wolverton publications:

- **Sc in fcc Al:** The DFT excess enthalpy of an isolated Sc impurity in fcc Al is approximately **1.094 eV/solute atom** (GGA), while the ordered L1₂-Al₃Sc has an excess enthalpy of 1.815 eV/solute atom, both referenced to fcc Al and fcc Sc (mao2011firstprinciplesstudyof pages 6-6, mao2011firstprinciplesstudyof pages 4-6). The solvus-derived experimental value of [4ΔH(Al₃Sc) − ΔH(Sc)] is −0.72 eV (Hatch) or −0.61 eV (Fujikawa et al.), in excellent agreement with the PP-calculated value of −0.75 eV (asta1998firstprinciplescalculationsof pages 7-9).

- **Other solutes:** The Wolverton & Ozoliņš (2006) database (Phys. Rev. B 73, 144104) provides comprehensive PBE/VASP dilute solution enthalpies for Zr, Sc, Mn, Cr, Ti, V, Fe, Ni, Cu, Mg, Si, Zn, and many others in fcc Al. This paper was unobtainable for direct numerical extraction; users should consult Table I of that reference. Cross-referenced solution enthalpies are consistent with the solute-vacancy binding enthalpies computed by Simonovic & Sluiter (2009) (simonovic2009impuritydiffusionactivation pages 5-6, simonovic2009impuritydiffusionactivation pages 6-8): elements with strong Al–TM d-hybridization (Ti, V, Cr, Zr, Mn) have strongly negative solute-vacancy binding (repulsive, Hbind < 0), while simple-metal solutes (Mg, Zn, Cu, Si) have near-zero or weakly attractive binding.

---

### 4. Solvus Data and Solid Solubility

**Zr in fcc Al:**
- **Equilibrium (vs. D0₂₃-Al₃Zr):** Maximum experimental solubility is **0.083 at.% Zr** at the peritectic temperature (~934 K) (clouet2002firstprinciplesstudyof pages 1-2). The DFT-computed solvus (Clouet et al. 2002, without entropy correction) gives only 0.0016 at.% at the peritectic, approximately 50× too low (clouet2002firstprinciplesstudyof pages 11-12). After correcting the vibrational entropy of the solid solution, agreement with experimental data is restored using the parameterization Ω = −110.42 + 10.07 × 10⁻³T mRy/atom (clouet2002firstprinciplesstudyof pages 11-12).
- **Metastable (vs. L1₂-Al₃Zr):** The predicted metastable solvus gives a maximum solubility of **0.275 at.% Zr** (clouet2002firstprinciplesstudyof pages 11-12). Rapidly solidified alloys can contain up to 3 at.% Zr in supersaturated solid solution (clouet2002firstprinciplesstudyof pages 1-2).

**Sc in fcc Al (vs. L1₂-Al₃Sc):**
- The experimental solvus gives [4ΔH(Al₃Sc) − ΔH(Sc)] = −0.61 eV (Fujikawa) or −0.72 eV (Hatch), and ΔS(Sc) − 4ΔS(Al₃Sc) = 1.4kB (Fujikawa) (asta1998firstprinciplescalculationsof pages 7-9). DFT without vibrational entropy underestimates the solubility by approximately a factor of 10 at 950 K (asta1998firstprinciplescalculationsof pages 7-9). Including vibrational entropy (the excess vibrational formation entropy is **2.66 kB/solute atom** for Sc, equivalent to −22.1 J K⁻¹ mol⁻¹) produces an approximately 14-fold increase in calculated Sc solubility and brings the DFT solvus into excellent agreement with experiment (mao2011firstprinciplesstudyof pages 6-6).

**Mn in fcc Al (vs. Al₆Mn) and Cr in fcc Al (vs. Al₇Cr):** Source-matched first-principles solvus predictions for these systems were not recovered from the literature surveyed. CALPHAD assessments provide parameterized solvus curves.

---

### 5. Elastic Constants and Lattice Parameters

| Phase / structure | Method, temperature | Lattice parameter (Å) | C₁₁ (GPa) | C₁₂ (GPa) | C₄₄ (GPa) | Bulk modulus B (GPa) | Source and qualification |
|---|---|---:|---:|---:|---:|---:|---|
| fcc Al | Experiment, ≈300 K; single crystal | 4.0495 | 107.3 | 60.9 | 28.3 | 76.4 | Standard room-temperature reference values; no primary source was present in the retrieved evidence set. B = (C₁₁ + 2C₁₂)/3. |
| L1₂-Al₃Sc | Experiment, 298 K; single crystal | 4.103 | 189 | 43 | 66 | 91.7 | Single-crystal values compiled by Gupta et al.; uncertainties were not shown for this row in the extracted table (gupta2021acombinedexperimental pages 5-6, gupta2021acombinedexperimental pages 6-7). |
| L1₂-Al₃Sc | Experiment, 298 K; polycrystalline specimen interpreted as cubic constants | 4.103 | 182.6 ± 2.1 | 45.9 ± 0.6 | 68.4 ± 0.8 | 91.5 ± 1.1 | Specimen was slightly Sc-rich; values and uncertainties are from Ref. 58 as compiled by Gupta et al. (gupta2021acombinedexperimental pages 5-6, gupta2021acombinedexperimental pages 6-7). |
| L1₂-Al₃Sc | DFT-PBE, PAW-VASP, 0 K; Gupta et al. | 4.103 | 184.59 | 42.03 | 73.23 | 89.55 | Fully relaxed static-lattice calculation; VASP/PAW/PBE methodology is specified in the source (gupta2021acombinedexperimental pages 4-5, gupta2021acombinedexperimental pages 5-6). |
| L1₂-Al₃Sc | DFT-PBE, 0 K; Cao and Qiao | 4.0703 | 191.29 | 41.86 | 74.02 | 91.67 | EOS fitting also gave a = 4.0907 Å; the discrepancy between the two reported optimized lattice parameters should be retained when benchmarking (cao2026firstprinciplesinvestigationinto pages 2-4). |
| L1₂-Al₃Zr | DFT-PBE, 0 K; Escobar | NR | 175.8 | 66.2 | 72.5 | 102.7 | Present calculation in Escobar’s compilation (escobar2022newdebyeformalism pages 157-158). |
| L1₂-Al₃Zr | DFT, multiple studies | 4.106 (representative PBE) | 167.6–184.0 | 60.1–66.2 | 68.0–73.8 | 95.9–104.9 | Literature calculations compiled by Escobar give individual triplets, including 176/62/68, 184/65.2/73.8 and 174.6/65.6/69.2 GPa; PBE lattice calculations give 4.106–4.107 Å (escobar2022newdebyeformalism pages 157-158, meng2023theeffectof pages 5-7). |
| L1₂-Al₃Zr | Experiment | Not directly established | NR | NR | NR | NR | L1₂-Al₃Zr is metastable, normally observed as nanoscale coherent precipitates; a bulk single-crystal experimental elastic tensor was not recovered. |
| D0₂₃-Al₃Zr | DFT / experiment | NR | NR | NR | NR | NR | No source-matched numerical elastic tensor was recovered. D0₂₃-Al₃Zr has tetragonal I4/mmm symmetry and therefore **six**, not nine, independent elastic constants: C₁₁, C₁₂, C₁₃, C₃₃, C₄₄ and C₆₆. Numerical values should not be inferred from cubic L1₂ data. |


*Table: Single-crystal elastic constants and lattice parameters for fcc Al and Al₃Sc/Al₃Zr phases, separating experiment from DFT. The table also corrects the symmetry count for tetragonal D0₂₃-Al₃Zr and flags missing bulk experimental data.*

Key points: For L1₂-Al₃Sc, the experimental single-crystal/polycrystalline elastic constants (C₁₁ = 182.6 ± 2.1, C₁₂ = 45.9 ± 0.6, C₄₄ = 68.4 ± 0.8 GPa) agree well with DFT-PBE values (C₁₁ ≈ 185–191, C₁₂ ≈ 42–44, C₄₄ ≈ 71–74 GPa) (gupta2021acombinedexperimental pages 5-6, gupta2021acombinedexperimental pages 6-7, cao2026firstprinciplesinvestigationinto pages 2-4). For L1₂-Al₃Zr, only DFT values are available (C₁₁ ≈ 168–184, C₁₂ ≈ 60–66, C₄₄ ≈ 68–74 GPa) since this phase is metastable and not available as bulk single crystals (escobar2022newdebyeformalism pages 157-158, meng2023theeffectof pages 5-7). D0₂₃-Al₃Zr has tetragonal symmetry (I4/mmm) with six independent elastic constants; no source-matched numerical values were recovered.

---

### 6. Interfacial Energies and Diffusion Parameters

| Property | System / species | Method / state | (100)/(001) (mJ/m²) | (110) (mJ/m²) | (111) (mJ/m²) | Qcalc (kJ/mol) | Qexp (kJ/mol) | D₀,exp (10⁻⁴ m²/s) | Notes / source |
|---|---|---|---:|---:|---:|---:|---:|---:|---|
| Coherent interfacial energy | Al/L1₂-Al₃Sc | DFT-LDA, pseudopotential, relaxed; Asta et al. | 192 | — | 226 | — | — | — | Corresponding unrelaxed values are 201 and 264 mJ/m²; no (110) value was reported (asta1998firstprinciplescalculationsof pages 5-6, asta1998firstprinciplescalculationsof pages 9-10) |
| Coherent interfacial energy | Al/L1₂-Al₃Sc | EAM; Hyland et al. | 33 | 51 | 78 | — | — | — | Semiempirical EAM values are far below the DFT results and should not be treated as equivalent reference data (asta1998firstprinciplescalculationsof pages 9-10) |
| Coherent interfacial energy | Al/L1₂-Al₃Sc | DFT-LDA, relaxed; Mao et al. | 176 | 193 | 203 | — | — | — | Orientation-resolved 0 K calculation (mao2011firstprinciplesstudyof pages 6-8) |
| Coherent interfacial energy | Al/L1₂-Al₃Sc | DFT-GGA, relaxed; Mao et al. | 165 | 178 | 189 | — | — | — | GGA lowers all three energies relative to LDA (mao2011firstprinciplesstudyof pages 6-8) |
| Coherent interfacial energy | Al/L1₂-Al₃Zr | DFT, relaxed; Huang et al. | 138 | 49 | 57 | — | — | — | Source labels the first orientation (001), symmetry-equivalent to cubic (100); values are interface—not surface—energies (元春黄2023interfacialbehaviorelectronic pages 4-5) |
| Diffusion | Al self-diffusion | DFT / experiment | — | — | — | 121 | 120.4–144.4 | 0.035–1.7 | Vacancy-mediated diffusion in fcc Al; experimental spread compiled by Simonovic and Sluiter (simonovic2009impuritydiffusionactivation pages 5-6) |
| Impurity diffusion in Al | Sc | DFT, non-spin-polarized / experiment | — | — | — | 147 | 173 | 5.31 | DFT underestimates the measured activation energy by 26 kJ/mol (simonovic2009impuritydiffusionactivation pages 5-6) |
| Impurity diffusion in Al | Zr | DFT, non-spin-polarized / experiment | — | — | — | 182 | 242 | 728 | Very large experimental prefactor; DFT underestimates Q by 60 kJ/mol (simonovic2009impuritydiffusionactivation pages 6-8) |
| Impurity diffusion in Al | Cr | DFT non-spin-polarized / spin-polarized; experiment | — | — | — | 241 / 200 | 253; 261.9 | 1850 | Magnetic polarization lowers calculated Q by 41 kJ/mol, but the non-spin-polarized result agrees better with high-temperature diffusion experiments (simonovic2009impuritydiffusionactivation pages 6-8, simonovic2009impuritydiffusionactivation pages 10-11) |
| Impurity diffusion in Al | Mn | DFT non-spin-polarized / spin-polarized; experiment | — | — | — | 228 / 168 | 211.4–229 | 104–1275 | Magnetic polarization lowers calculated Q by 60 kJ/mol; the non-spin-polarized result better matches experiment (simonovic2009impuritydiffusionactivation pages 6-8, simonovic2009impuritydiffusionactivation pages 10-11) |


*Table: Orientation-resolved coherent Al/Al₃Sc and Al/Al₃Zr interfacial energies are paired with calculated and measured Arrhenius diffusion parameters. The table highlights strong method dependence in interface energies and magnetic-state sensitivity for Cr and Mn diffusion.*

**Coherent interfacial energies:** For Al/L1₂-Al₃Sc, the first-principles LDA values of Asta et al. (1998) are (100) 192 and (111) 226 mJ/m² (asta1998firstprinciplescalculationsof pages 9-10), while GGA values from Mao et al. (2011) give (100) 165, (110) 178, (111) 189 mJ/m² (mao2011firstprinciplesstudyof pages 6-8). There is a significant functional dependence (~15% spread). Finite-temperature configurational disorder reduces the anisotropy, primarily lowering the (111) energy (asta1998firstprinciplescalculationsof pages 7-9). For Al/L1₂-Al₃Zr, DFT values from Huang et al. (2023) are (001) 138, (110) 49, (111) 57 mJ/m² (元春黄2023interfacialbehaviorelectronic pages 4-5). The (100) value for Al₃Zr is notably lower than for Al₃Sc, consistent with the smaller lattice mismatch.

**Impurity diffusion in Al:** From the comprehensive DFT study of Simonovic & Sluiter (2009), the computed activation energies Q (kJ/mol) using the five-frequency model are: Al self-diffusion 121, Sc 147, Zr 182, Ti 208, Cr 241 (non-spin-polarized) / 200 (spin-polarized), Mn 228 / 168, Fe 205, Co 180, Ni 144, Cu 114, Mg 117, Zn 118, Si 113 (simonovic2009impuritydiffusionactivation pages 5-6, simonovic2009impuritydiffusionactivation pages 6-8). Experimental values are: Sc 173, Zr 242, Cr 253–262, Mn 211–229, Fe 183–259, Ni 144–146, Cu 134–136, Mg 121–130 kJ/mol (simonovic2009impuritydiffusionactivation pages 5-6, simonovic2009impuritydiffusionactivation pages 6-8). **For Cr and Mn, the non-spin-polarized DFT result agrees better with experiment than the spin-polarized result**, suggesting that at diffusion-relevant temperatures the magnetic state is quenched (simonovic2009impuritydiffusionactivation pages 9-10). For Sc and Zr, the DFT activation energies are significantly lower than experiment (by ~26 and ~60 kJ/mol, respectively), possibly due to the involvement of divacancy or other diffusion mechanisms not captured by the monovacancy five-frequency model (simonovic2009impuritydiffusionactivation pages 9-10). Experimental D₀ values for TM impurities (Sc: 5.3 × 10⁻⁴, Zr: 728 × 10⁻⁴, Cr: 1850 × 10⁻⁴, Mn: 104–1275 × 10⁻⁴ m²/s) are 1–6 orders of magnitude larger than D₀ for Al self-diffusion (~0.1–1.7 × 10⁻⁴ m²/s), confirming that the TM solute-vacancy interchange is the rate-determining step (simonovic2009impuritydiffusionactivation pages 10-11).

---

### Limitations and Gaps

Several requested quantities could not be recovered from the available literature:
1. The Wolverton & Ozoliņš (2006) first-principles database (Phys. Rev. B 73, 144104) was unobtainable; individual dilute solution enthalpies for all 12 requested solutes should be extracted directly from that reference.
2. Formation enthalpies of Al–Cr intermetallics (Al₇Cr, Al₁₁Cr₂, Al₄Cr, Al₈Cr₅, AlCr₂) and Mn₂Zr require dedicated DFT studies or CALPHAD database extraction.
3. Elastic constants for D0₂₃-Al₃Zr were not found with sufficient numerical detail.
4. No systematic PBE vs. r2SCAN comparison for Al–Mn or Al–Cr intermetallics was identified.
5. First-principles solvus predictions for Mn and Cr in Al were not recovered.

All values should be verified against the original typeset publications before use as universal potential benchmarks, paying particular attention to the per-formula-unit vs. per-mole-of-atoms normalization convention.

References

1. (clouet2002firstprinciplesstudyof pages 2-3): Emmanuel Clouet, J. M. Sanchez, and C. Sigli. First-principles study of the solubility of zr in al. Physical Review B, 65:094105, Feb 2002. URL: https://doi.org/10.48550/arxiv.cond-mat/0401430, doi:10.48550/arxiv.cond-mat/0401430. This article has 138 citations and is from a domain leading peer-reviewed journal.

2. (huang2019pressuredependenceofmechanical pages 4-8): Hanqing Huang, Weicheng Wang, Qiuhong Yuan, Xixin Rao, Yuhai Jing, Guangbin Yi, Lan Luo, and Yong Liu. Pressure-dependence of mechanical and thermodynamic properties of al3zr in al–li alloys from first-principles calculations. Philosophical Magazine, 99:971-991, Jan 2019. URL: https://doi.org/10.1080/14786435.2019.1567946, doi:10.1080/14786435.2019.1567946. This article has 13 citations and is from a peer-reviewed journal.

3. (maciag2018enthalpyofformation pages 6-7): Tomasz Maciąg. Enthalpy of formation of intermetallic phases from al–zr system determined by calorimetric solution method. Journal of Thermal Analysis and Calorimetry, 134:423-431, Oct 2018. URL: https://doi.org/10.1007/s10973-017-6917-9, doi:10.1007/s10973-017-6917-9. This article has 28 citations and is from a peer-reviewed journal.

4. (maciag2018enthalpyofformation pages 9-9): Tomasz Maciąg. Enthalpy of formation of intermetallic phases from al–zr system determined by calorimetric solution method. Journal of Thermal Analysis and Calorimetry, 134:423-431, Oct 2018. URL: https://doi.org/10.1007/s10973-017-6917-9, doi:10.1007/s10973-017-6917-9. This article has 28 citations and is from a peer-reviewed journal.

5. (maciag2018enthalpyofformation pages 7-9): Tomasz Maciąg. Enthalpy of formation of intermetallic phases from al–zr system determined by calorimetric solution method. Journal of Thermal Analysis and Calorimetry, 134:423-431, Oct 2018. URL: https://doi.org/10.1007/s10973-017-6917-9, doi:10.1007/s10973-017-6917-9. This article has 28 citations and is from a peer-reviewed journal.

6. (gupta2021acombinedexperimental pages 5-6): Ankit Gupta, Bengü Tas, Dominique Korbmacher, Biswanath Dutta, Yulia Neitzel, Blazej Grabowski, Tilmann Hickel, Vladimir Esin, Sergiy V. Divinski, Gerhard Wilde, and Jörg Neugebauer. A combined experimental and first-principles based assessment of finite-temperature thermodynamic properties of intermetallic al3sc. Materials, 14:1837, Apr 2021. URL: https://doi.org/10.3390/ma14081837, doi:10.3390/ma14081837. This article has 16 citations.

7. (gupta2021acombinedexperimental pages 4-5): Ankit Gupta, Bengü Tas, Dominique Korbmacher, Biswanath Dutta, Yulia Neitzel, Blazej Grabowski, Tilmann Hickel, Vladimir Esin, Sergiy V. Divinski, Gerhard Wilde, and Jörg Neugebauer. A combined experimental and first-principles based assessment of finite-temperature thermodynamic properties of intermetallic al3sc. Materials, 14:1837, Apr 2021. URL: https://doi.org/10.3390/ma14081837, doi:10.3390/ma14081837. This article has 16 citations.

8. (gupta2021acombinedexperimental pages 6-7): Ankit Gupta, Bengü Tas, Dominique Korbmacher, Biswanath Dutta, Yulia Neitzel, Blazej Grabowski, Tilmann Hickel, Vladimir Esin, Sergiy V. Divinski, Gerhard Wilde, and Jörg Neugebauer. A combined experimental and first-principles based assessment of finite-temperature thermodynamic properties of intermetallic al3sc. Materials, 14:1837, Apr 2021. URL: https://doi.org/10.3390/ma14081837, doi:10.3390/ma14081837. This article has 16 citations.

9. (mao2011firstprinciplesstudyof pages 2-3): Z. Mao, W. Chen, D.N. Seidman, and C. Wolverton. First-principles study of the nucleation and stability of ordered precipitates in ternary al–sc–li alloys. Acta Materialia, 59:3012-3023, May 2011. URL: https://doi.org/10.1016/j.actamat.2011.01.041, doi:10.1016/j.actamat.2011.01.041. This article has 207 citations and is from a highest quality peer-reviewed journal.

10. (mihalkovic2023formationenthalpiesof pages 3-4): Marek Mihalkovič and Michael Widom. Formation enthalpies of al–mn–pd and the structure of the i-almnpd quasicrystal. Rendiconti Lincei. Scienze Fisiche e Naturali, 34:671-680, Jun 2023. URL: https://doi.org/10.1007/s12210-023-01165-1, doi:10.1007/s12210-023-01165-1. This article has 5 citations.

11. (mihalkovic2023formationenthalpiesof pages 2-3): Marek Mihalkovič and Michael Widom. Formation enthalpies of al–mn–pd and the structure of the i-almnpd quasicrystal. Rendiconti Lincei. Scienze Fisiche e Naturali, 34:671-680, Jun 2023. URL: https://doi.org/10.1007/s12210-023-01165-1, doi:10.1007/s12210-023-01165-1. This article has 5 citations.

12. (cui2023thermodynamicanalysisof pages 71-77): Jin-Jiang Cui. Thermodynamic analysis of chemical interactions of the zr-cr-o and u-cr-o systems at high temperatures for the evaluation of atf (accident tolerant fuel) under accidental conditions. Unknown journal, 2023. URL: https://doi.org/10.70675/13c4097azbb62z48a3zbbeaz78dfa18dc2ba, doi:10.70675/13c4097azbb62z48a3zbbeaz78dfa18dc2ba.

13. (wang2001thermodynamicassessmentof pages 2-3): Tao Wang, Zhanpeng Jin, and Ji-Cheng Zhao. Thermodynamic assessment of the al-zr binary system. Oct 2001. URL: https://doi.org/10.1361/105497101770332695, doi:10.1361/105497101770332695. This article has 178 citations.

14. (huang2019pressuredependenceofmechanical pages 13-18): Hanqing Huang, Weicheng Wang, Qiuhong Yuan, Xixin Rao, Yuhai Jing, Guangbin Yi, Lan Luo, and Yong Liu. Pressure-dependence of mechanical and thermodynamic properties of al3zr in al–li alloys from first-principles calculations. Philosophical Magazine, 99:971-991, Jan 2019. URL: https://doi.org/10.1080/14786435.2019.1567946, doi:10.1080/14786435.2019.1567946. This article has 13 citations and is from a peer-reviewed journal.

15. (clouet2002firstprinciplesstudyof pages 7-8): Emmanuel Clouet, J. M. Sanchez, and C. Sigli. First-principles study of the solubility of zr in al. Physical Review B, 65:094105, Feb 2002. URL: https://doi.org/10.48550/arxiv.cond-mat/0401430, doi:10.48550/arxiv.cond-mat/0401430. This article has 138 citations and is from a domain leading peer-reviewed journal.

16. (castillosanchez2024synthesisandcharacterization pages 14-15): JR Castillo-Sánchez. Synthesis and characterization of (al, si) ₃ (zr, ti)-d0₂₂/d0₂₃ intermetallics: understanding the stability of silicon substitution. Unknown journal, 2024.

17. (mao2011firstprinciplesstudyof pages 6-6): Z. Mao, W. Chen, D.N. Seidman, and C. Wolverton. First-principles study of the nucleation and stability of ordered precipitates in ternary al–sc–li alloys. Acta Materialia, 59:3012-3023, May 2011. URL: https://doi.org/10.1016/j.actamat.2011.01.041, doi:10.1016/j.actamat.2011.01.041. This article has 207 citations and is from a highest quality peer-reviewed journal.

18. (mao2011firstprinciplesstudyof pages 4-6): Z. Mao, W. Chen, D.N. Seidman, and C. Wolverton. First-principles study of the nucleation and stability of ordered precipitates in ternary al–sc–li alloys. Acta Materialia, 59:3012-3023, May 2011. URL: https://doi.org/10.1016/j.actamat.2011.01.041, doi:10.1016/j.actamat.2011.01.041. This article has 207 citations and is from a highest quality peer-reviewed journal.

19. (asta1998firstprinciplescalculationsof pages 7-9): Mark Asta, S. M. Foiles, and A. A. Quong. First-principles calculations of bulk and interfacial thermodynamic properties for fcc-based al-sc alloys. Physical Review B, 57:11265-11275, May 1998. URL: https://doi.org/10.1103/physrevb.57.11265, doi:10.1103/physrevb.57.11265. This article has 150 citations and is from a domain leading peer-reviewed journal.

20. (simonovic2009impuritydiffusionactivation pages 5-6): Darko Simonovic and Marcel H. F. Sluiter. Impurity diffusion activation energies in al from first principles. Physical Review B, 79:054304, Feb 2009. URL: https://doi.org/10.1103/physrevb.79.054304, doi:10.1103/physrevb.79.054304. This article has 210 citations and is from a domain leading peer-reviewed journal.

21. (simonovic2009impuritydiffusionactivation pages 6-8): Darko Simonovic and Marcel H. F. Sluiter. Impurity diffusion activation energies in al from first principles. Physical Review B, 79:054304, Feb 2009. URL: https://doi.org/10.1103/physrevb.79.054304, doi:10.1103/physrevb.79.054304. This article has 210 citations and is from a domain leading peer-reviewed journal.

22. (clouet2002firstprinciplesstudyof pages 1-2): Emmanuel Clouet, J. M. Sanchez, and C. Sigli. First-principles study of the solubility of zr in al. Physical Review B, 65:094105, Feb 2002. URL: https://doi.org/10.48550/arxiv.cond-mat/0401430, doi:10.48550/arxiv.cond-mat/0401430. This article has 138 citations and is from a domain leading peer-reviewed journal.

23. (clouet2002firstprinciplesstudyof pages 11-12): Emmanuel Clouet, J. M. Sanchez, and C. Sigli. First-principles study of the solubility of zr in al. Physical Review B, 65:094105, Feb 2002. URL: https://doi.org/10.48550/arxiv.cond-mat/0401430, doi:10.48550/arxiv.cond-mat/0401430. This article has 138 citations and is from a domain leading peer-reviewed journal.

24. (cao2026firstprinciplesinvestigationinto pages 2-4): Huiyun Cao and Jian Qiao. First-principles investigation into the elastic anisotropy and thermodynamic properties of the l12-type scal3 phase in aluminum alloys. Crystals, 16(6):357, May 2026. URL: https://doi.org/10.3390/cryst16060357, doi:10.3390/cryst16060357. This article has 1 citations.

25. (escobar2022newdebyeformalism pages 157-158): JAJ Escobar. New debye formalism within the quasiharmonic approximation for the calculation of thermodynamic properties and its application to aluminum alloys. Unknown journal, 2022.

26. (meng2023theeffectof pages 5-7): Yanan Meng, Shuo Wang, Hui Su, Chi Zhang, Bing Wang, Cheng-Peng Xue, and Jun-Sheng Wang. The effect of point defects on young’s modulus of the off-stoichiometric al3x (x = li, sc, and zr) phases: a first-principles study. Metals, 14:30, Dec 2023. URL: https://doi.org/10.3390/met14010030, doi:10.3390/met14010030. This article has 8 citations.

27. (asta1998firstprinciplescalculationsof pages 5-6): Mark Asta, S. M. Foiles, and A. A. Quong. First-principles calculations of bulk and interfacial thermodynamic properties for fcc-based al-sc alloys. Physical Review B, 57:11265-11275, May 1998. URL: https://doi.org/10.1103/physrevb.57.11265, doi:10.1103/physrevb.57.11265. This article has 150 citations and is from a domain leading peer-reviewed journal.

28. (asta1998firstprinciplescalculationsof pages 9-10): Mark Asta, S. M. Foiles, and A. A. Quong. First-principles calculations of bulk and interfacial thermodynamic properties for fcc-based al-sc alloys. Physical Review B, 57:11265-11275, May 1998. URL: https://doi.org/10.1103/physrevb.57.11265, doi:10.1103/physrevb.57.11265. This article has 150 citations and is from a domain leading peer-reviewed journal.

29. (mao2011firstprinciplesstudyof pages 6-8): Z. Mao, W. Chen, D.N. Seidman, and C. Wolverton. First-principles study of the nucleation and stability of ordered precipitates in ternary al–sc–li alloys. Acta Materialia, 59:3012-3023, May 2011. URL: https://doi.org/10.1016/j.actamat.2011.01.041, doi:10.1016/j.actamat.2011.01.041. This article has 207 citations and is from a highest quality peer-reviewed journal.

30. (元春黄2023interfacialbehaviorelectronic pages 4-5): 勇黎， 积珺严， 绒付， 燮义张， 元春黄. Interfacial behavior, electronic properties, and microme-chanics properties of l12-al3zr/al alloy. Unknown journal, 2023.

31. (simonovic2009impuritydiffusionactivation pages 10-11): Darko Simonovic and Marcel H. F. Sluiter. Impurity diffusion activation energies in al from first principles. Physical Review B, 79:054304, Feb 2009. URL: https://doi.org/10.1103/physrevb.79.054304, doi:10.1103/physrevb.79.054304. This article has 210 citations and is from a domain leading peer-reviewed journal.

32. (simonovic2009impuritydiffusionactivation pages 9-10): Darko Simonovic and Marcel H. F. Sluiter. Impurity diffusion activation energies in al from first principles. Physical Review B, 79:054304, Feb 2009. URL: https://doi.org/10.1103/physrevb.79.054304, doi:10.1103/physrevb.79.054304. This article has 210 citations and is from a domain leading peer-reviewed journal.
