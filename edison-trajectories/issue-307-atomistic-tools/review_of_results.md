# Edison ANALYSIS: review_of_results

- Task ID: `092375a0-28e5-488d-95bb-306ba0739dae`
- Status: success
- Submitted: 2026-12-01 21:36 UTC
- Fetched for issue 307 (atomate2, DataBridge, MatClaw, AtomisticSkills)

## Query

You are reviewing a technical note written for the principal investigator of a university lab that designs aluminium alloys for laser powder bed fusion (Al-Zr and Al-Mn-Cr-Zr, with Al-Sc as the reference). The note (README.md) reports calculations run with atomate2 and universal machine-learned interatomic potentials on a CPU-only CI runner, a test of feeding computed energies into an open CALPHAD database through ESPEI and pycalphad, and an assessment of four tools (atomate2, DataBridge, MatClaw, AtomisticSkills). The JSON files are the result files the note's tables were generated from. The last file is the lab's earlier CALPHAD strategy.

Act as a sceptical expert referee in computational thermodynamics and CALPHAD. Please:
1. Check the note's numerical claims against the attached JSON files and list any that the data do not support, are mis-stated, or are stated with more confidence than the data allow. Quote the claim and the numbers.
2. Check the physics and the reasoning: the formation-energy referencing, the quasi-harmonic formation entropies, the dilute-limit solvus expression x = exp(-(dE + dF_vib)/kT), the relation that a change dG in the Gibbs energy of Al3Zr multiplies the solubility by exp(4 dG / RT), the construction 'DFT energy difference at 0 K plus potential phonons', and the partitioning energies. Point out errors, missing terms (configurational, anharmonic, electronic, magnetic, coherency strain) and whether each omission could change a conclusion.
3. Compare the key reference values the note relies on with the literature you know: the L1_2 - D0_23 energy difference of Al3Zr, the Zr and Sc solvus in Al, the formation enthalpy and vibrational formation entropy of Al3Sc and Al3Zr, the elastic constants, and the Cr2Zr formation enthalpy. Say where the note is wrong or out of date.
4. Judge the recommendations: are they the right priorities for this lab, is anything important missing, and is any recommendation not supported by the evidence in the note?
5. List the three most important changes you would require before this note is used to decide where the lab spends effort.
Be specific and concise. Do not summarize the note back.

## Answer

## Referee verdict

**I would not use this note to allocate research effort without major revision.** The workflow demonstration is useful, and most table entries reproduce the supplied summaries. But the principal solvus recommendation combines inconsistent finite-temperature models, the phonons are not independently validated, and the argument for abandoning Cr–Zr first-principles work overlooks decisive 2024 literature.

I checked all five JSON files and the earlier strategy. These are summary outputs—not the scripts, raw calculations, TDB, or CI logs—so I can verify arithmetic and internal consistency, not convergence or execution provenance.

## 1. Claims requiring correction or qualification

| Claim quoted from README | What the evidence supports |
|---|---|
| “The choice of functional, not the potential, is the larger uncertainty.” | Not established. MACE’s **9.4 meV/atom** mean absolute error uses **120 compounds**; PBE–r2SCAN’s **38.9** uses **69**, including only **20 Mn/Cr compounds** for the quoted **63.9**. These are different populations. Reproducing a training-related PBE dataset is not independent accuracy against nature. Training overlap and matched-subset errors are needed. |
| “MACE-MPA-0 is within a factor of 2 to 4 of the assessed solvus for both solutes.” | Approximately true over selected conditions, not a demonstrated general accuracy. At **700 K**, computed/reference ratios are **4.28** for stable Zr, **2.19** for metastable Zr, and **0.225** for Sc—Sc is **4.44 times too low**. At **900 K**, they are **3.00, 1.61, 0.291**. |
| “Adding the phonon entropy brings it back within a factor of 2 to 3.” | Only approximately for **D0₂₃**: assessed/computed is **3.22 at 700 K**, **2.21 at 900 K**. For **L1₂**, it is **7.23** and **4.80**. Moreover, this replacement predicts L1₂ below D0₂₃: its solvus ratio is **0.668** and **0.610**. This is not a satisfactory description of phase stability. |
| “Using the DFT value instead triples the metastable Zr solubility at 700 K.” | The stored **constant-gap** modification supports this sensitivity: **0.011713 versus 0.003842 at.%**, a factor **3.05**. But it does **not** include the recommended MACE phonon difference. Including that difference gives approximately **0.00546 at.%**, only **1.42 times** the original value. The headline and recommended methodology are not the same calculation. |
| “The error is in the 0 K energy, not the phonons.” | Unsupported attribution. MACE’s gap changes from **+3.71 meV/atom at 0 K**, including vibrational effects, to **−9.96 at 900 K**. Replacing the static gap prevents the crossover; that does not establish that the **13.67 meV/atom** temperature-dependent change is correct. |
| “Solubility drops 300 to 900 times.” | Reasonable rounding for the **stable D0₂₃ PBE/MACE cases at 700–900 K**: factors **287–885**. Not a general statement about all compounds, potentials, or metastable solvi; PBE L1₂ at 900 K drops **204-fold**. State the scope. |
| “Mn and Cr are rejected by at least 0.4 eV, a partition ratio of about 10⁻³ at 700 K.” | The least-positive quoted energies give Boltzmann factors **1.1 × 10⁻³ for Mn** from **0.41 eV**, but **1.5 × 10⁻⁵ for Cr** from **0.67 eV**, before site multiplicities and entropy corrections. No partitioning result file is supplied, so the energies and exchange reaction cannot be audited. |
| “Aluminium is within 10% of experiment on every column”; “Al and L1₂ Al₃Zr are within 12%.” | Minor overstatements: Al expansion is **61.64 versus 69**, **10.67% low**; entropy **31.23 versus 28.3**, **10.35% high**. L1₂ Al₃Zr C₁₂ is **74.39 versus 66 GPa**, **12.71% high**. |

Additional evidence limitations matter:

- **“No ternary compound is known”** cannot be inferred from a small Materials Project collection. Database absence is not experimental absence.
- The elastic tables for MACE are supplied, but the **MatterSim elastic/phonon values**, polymorph-specific static energies, individual compound benchmarks, partitioning, timings, installation results, and agent tests cannot be independently reconstructed from these attachments.
- The claimed solver threshold of approximately **10⁻⁸ mole fraction** is not established. For the PBE D0₂₃ case at 700 K, the dilute estimate is **2.895 × 10⁻⁸**, whereas direct minimization returns **1.124 × 10⁻⁹**. Report failures by case and solver settings, not as a universal threshold.

## 2. Physics and thermodynamic reasoning

### Referencing and solvus equations

Using each potential’s own elemental references is correct for **internally consistent formation energies**:

\[
\Delta E_f=E(\mathrm{Al}_3X)/4-\tfrac34E(\mathrm{Al})-\tfrac14E(X).
\]

But the elemental structures, magnetic states, Materials Project corrections, and functional-specific references must be documented. Static 0 K energies, 298 K enthalpies, and CALPHAD Gibbs energies are different quantities. Never insert raw ML absolute energies onto a DFT or SGTE reference scale.

For dissolution, the balanced reaction is

\[
\mathrm{Al}_3X+(N-4)\mathrm{Al}\rightarrow\mathrm{Al}_{N-1}X.
\]

Thus the required energy is **per dissolved solute**, not per compound atom. In formation-energy notation, \(\Delta E_{\rm diss}=E_{\rm imp}-4\Delta E_f\). The supplied Zr numbers are consistent with that factor: approximately \(-1.322-4(-0.476)=0.582\) eV.

The expression

\[
x=\exp[-(\Delta E_{\rm diss}+\Delta F_{\rm vib,diss})/k_BT]
\]

is a valid **ideal, infinitely dilute, stress-free, line-compound approximation**. Configurational entropy is **already implicit** in the exponential through \(k_BT\ln x\); it is not wholly missing. Nonideal activities, finite concentration, solute correlations, and precipitate disorder are omitted. One impurity per 108 atoms is **0.926 at.%**, so convergence toward infinite dilution needs testing, especially for the small phonon free-energy difference.

Likewise,

\[
x'/x\simeq\exp(4\,\delta g/RT)
\]

has the **correct sign and factor four** when \(\delta g=g'_{\rm compound}-g_{\rm compound}\) is in **J/mol of atoms**, the matrix model is unchanged, and the same dilute assumptions apply. For J/mol of formula units, omit the four. It is not an exact general equilibrium relation.

### Entropy, hybrid free energies, and missing terms

- **Formation entropy:** The subtraction is arithmetically correct. For D0₂₃, **25.50 − 0.75(31.23) − 0.25(45.61) = −9.325 J/mol-atoms/K**. However, the quoted elemental entropy errors alone contribute **3.85 J/mol-atoms/K** to this subtraction—far larger than the apparent **0.5** agreement with CALPHAD. This sensitivity does not itself supply a correction, because the compound entropy also has error. Bulk modulus alone does not determine vibrational entropy.
- **DFT plus potential phonons:** This is a defensible approximation, not a validated result. Use \(\Delta g_{\rm hybrid}(T)=\Delta E_{\rm DFT}^{\rm static}+[\Delta g_{\rm ML}^{\rm QHA}(T)-\Delta E_{\rm ML}^{\rm static}]\), with zero-point energy included once. Validate force constants, equilibrium volumes, supercell convergence, and the **difference between polymorphs**. Correct static ordering does not validate its temperature dependence.
- **Configurational disorder:** Matrix nonideality and precipitate antisites/mixed-sublattice entropy can change ternary partitioning and solvi. They are less likely to overturn the pure, ordered binary ground-state ranking.
- **Anharmonicity:** Quasi-harmonic calculations include volume-dependent frequencies, not explicit phonon–phonon anharmonicity. Its omission is not automatically fatal at ageing temperatures, but remains unbounded here and matters increasingly near melting.
- **Electronic excitations:** Often a smaller correction for these Al-rich phases at ageing temperatures, but not universally negligible. Published Al₃Sc work finds appreciable electronic effects near melting. This weakens high-temperature conclusions, not necessarily the 0 K ordering.
- **Magnetism:** Potentially conclusion-changing for Mn/Cr compounds, impurity energies, and elemental references. Spin-polarized training data—or CHGNet magnetic-moment predictions—do not constitute a finite-temperature magnetic free-energy model.
- **Coherency strain and interfaces:** The calculated bulk solvus is not automatically the solvus of coherent nanoparticles. Elastic misfit and capillarity shift equilibrium and affect nucleation; diffusion and interface energies determine whether precipitation occurs during an LPBF thermal cycle. A solvus alone does not “set” the precipitation driving force without matrix composition/activity.

For partitioning, the exchange reaction and displaced Al/Zr reservoir must be explicit. Zr-site substitution depends on the relevant \(\mu_{\rm Zr}-\mu_{\rm Al}\), not arbitrarily on pure elemental reservoirs. Finite-temperature site fractions also require sublattice multiplicities and activities. The reported positive energies justify further checking—not declaring zero Mn/Cr accommodation established.

## 3. Literature checks that change the interpretation

**Al₃Zr ordering:** The **approximately 23 meV/atom** gap is credible, not a new unresolved discovery. [Clouet, Sanchez and Sigli (2002)](https://doi.org/10.1103/PhysRevB.65.094105), Table II, give **1.71 mRy/atom = 23.3 meV/atom**, alongside a reported experimental transformation enthalpy of **1.69 mRy/atom = 23.0 meV/atom**. It is still sensible to reproduce this with a converged setup. But the note should not treat one DFT value as exact or leave the cited **41 meV/atom** discrepancy unexplained.

**Zr solvus and phonons:** The familiar maximum **0.083 at.% near 934 K** is reasonable; Clouet predicts a metastable maximum **0.275 at.%** after fitting the solution entropy. Crucially, its original calculation **already included vibrations** and still underestimated solubility. The README’s attribution of a roughly 50-fold underestimate to **“DFT without [phonons]” is wrong**. Also, Clouet found essentially equal vibrational free energies for L1₂ and D0₂₃, unlike the strong MACE temperature dependence. That discrepancy needs investigation. The note’s own assessed Zr-solvus fit extrapolates to only **0.0434 at.% at 934 K**: agreement with this database is not equivalent to agreement with experiment.

**Al₃Sc formation properties:** The quoted experimental formation enthalpy **−451 meV/atom**, approximately **−43.5 kJ/mol-atoms**, is reasonable. [Asta and Ozoliņš (2001)](https://doi.org/10.1103/PhysRevB.64.094104) calculated a formation entropy of **−0.77 kB/atom**, approximately **−6.40 J/mol-atoms/K**—supporting the scale of MACE’s **−6.199**, with temperature/reference qualifications. The conversion to **−2.98 kB per Sc** is correct; dropping the negative sign when comparing with “2.66” is not acceptable. The cited primary table must establish the definition and temperature. **Compound formation entropy and positive dissolution entropy are different reactions.**

**Sc solvus:** At 900 K the note predicts **0.0415 at.%**, versus **0.1427 at.%** from its assessed fit. That is a substantial residual discrepancy. The quoted experimental activation-energy range **0.61–0.72 eV** with entropy **1.4 kB** itself spans approximately **0.156–0.0377 at.%** at 900 K. It is too broad to validate the model by selecting compatible parameters.

**Al₃Zr formation enthalpy:** Do not omit calorimetry merely because an automated review flagged normalization. [Maciąg (2018)](https://doi.org/10.1007/s10973-017-6917-9), Eq. 1 and Table 3, reports **−51.6 ± 1.2 kJ/mol-atoms** for Al₃Zr. Its atom-fraction formulation resolves the normalization. Older measurements differ substantially. This does not make that measurement unquestionable, but it prevents treating **−43.3** from the database as experimental ground truth.

**Elastic constants:** The Al and Al₃Sc reference scales are reasonable. [Gupta et al. (2021)](https://doi.org/10.3390/ma14081837), Table 1, give Al₃Sc DFT **184.59, 42.03, 73.23 GPa**, and experimental polycrystal-derived values **182.6, 45.9, 68.4 GPa**. MACE’s **157.96, 59.55, 74.86** therefore remains materially inaccurate. **“None found” for D0₂₃ is an avoidable literature omission:** Clouet Table VI already lists room-temperature experimental **C₁₁=208.8, C₁₂=70.5, C₁₃=49.1, C₃₃=208.3, C₄₄=87.2, C₆₆=102.2 GPa**.

**Cr₂Zr: the major outdated conclusion.** [Cui et al. (2024)](https://doi.org/10.1016/j.jallcom.2024.175186), §§3.3–3.4, report direct calorimetry **−3.3 ± 3.8 kJ/mol-atoms**, or **−34 ± 39 meV/atom**, and C15 DFT **−4.241 kJ/mol-atoms**, or **−44.0 meV/atom**. That is compatible with the note’s PBE **−32**, not evidence of a 120 meV/atom PBE failure. The older approximately **−153 meV/atom** value came from **high-temperature vapor-pressure measurements**, not “one calorimetric value.” The new uncertainty is large, but the recommendation that Cr–Zr DFT is intrinsically untrustworthy is untenable. The r2SCAN **+169** still requires a reference-state and magnetic audit.

## 4. Recommendations: what I would retain and change

I support **atomate2 as an execution layer**, ML potentials for screening, and deferring additional agent infrastructure. Offline tests and successful workflow execution demonstrate software operability, not thermodynamic reliability. VASP and a cluster are options, not scientific prerequisites; the “minutes each” claim needs convergence benchmarks. Dilute substitutions require supercells, not merely the **4- and 8-atom pure-phase cells**.

I would prioritize **database/reference-state validation and experimental constraints before broad dopant calculations**. Substitution energies constrain CALPHAD endmembers and dilute derivatives; they do not determine ternary interactions, liquids, or phase boundaries by themselves. Missing explicit ternary parameters do not prove binary extrapolation is unusable, while a commercial database does not guarantee validated coverage. Confirm actual phases and assessments before purchasing or delegating “anything with Cr–Zr” to Thermo-Calc.

The earlier strategy’s binary assessment of ESPEI as “not viable” was unjustified: ESPEI is a fitting framework, not a catalogue of pre-existing assessments. Conversely, generating parameters from computed energies is not a new assessment. The essential LPBF gaps remain **solute trapping/back-diffusion, precipitation kinetics, vacancy-mediated diffusion, interfacial energies, coherency, and measured thermal histories**. Standard Scheil calculations alone cannot establish retained supersaturation.

## 5. Three changes I would require

1. **Repair the reference evidence:** replace the Cr₂Zr argument, correct the Clouet phonon claim, restore primary calorimetry and elastic references, and document units, structures, magnetic states, and energy corrections.
2. **Use one consistent finite-temperature model:** reconcile the constant-gap and DFT-plus-phonon solvi; validate the decisive phonon differences and dilute-cell convergence; propagate uncertainty into solvi rather than asserting a threefold correction.
3. **Make the effort allocation decision-driven:** identify which uncertain quantities change the lab’s composition/processing choices, check commercial database coverage, and validate a small binary/ternary experimental set before expanding calculations or agent infrastructure.

**Supporting files:** [numerical audit](referee_review/numerical_audit.json) and [primary-source BibTeX](referee_review/references.bib).

**Analytical decisions**
- I used unrounded JSON values and distinguished stored equilibrium points from Arrhenius fits.
- I treated the hybrid-solvus recalculation as a sensitivity calculation with the assessed matrix and D0₂₃ unchanged—not as a newly executed CALPHAD assessment.
- I distinguished unsupported claims from demonstrably incorrect ones; missing raw files prevent a convergence or provenance audit.
