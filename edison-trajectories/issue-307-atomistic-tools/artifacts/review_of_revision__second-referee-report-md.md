# second_referee_report.md



Edison artifact of task `21e30736-8e8a-4f0e-a82f-d78f53b1fb07` (review_of_revision).

# Second referee report

**Verdict: substantially improved, but not yet a validated basis for quantitative alloy-design priorities.** I would now support the proposed **small, staged validation programme**, not a broad dopant campaign or an asserted correction to the real metastable solvus.

I checked all six supplied JSON files. They establish summary-level consistency, not convergence or execution provenance. The scripts, per-entry benchmarks, 256-atom results, database and plotted images are not attached. I also rechecked Clouet’s phonon argument and the Al₃Sc elastic reference in the primary papers. Line numbers below refer to the revised `README.md`.

## 1. Disposition of my previous corrections

“Fully” means the particular correction is made; it does not certify the underlying calculation.

### Numerical claims and evidence

| Previous correction | Status | Revised text and assessment |
|---|---|---|
| Unmatched functional-versus-potential errors; training overlap | **Partly** | “On those same 69, MACE-MPA-0 is within 7 meV/atom of PBE” and “many of these structures were in its training data” (79). The caveat is right, but the new matched numbers are **not in the attachments**. Summary item 6 still says functional choice “matters more than anything else here.” |
| Overstated first-principles solvus agreement | **Fully in the main result** | “within a factor of 1.6 to 4.4” (222) correctly replaces the earlier claim. Recommendation 5 regresses to “within a factor of four” (371). |
| QHA compound replacement: stable versus metastable solvus | **Partly** | “Against D0₂₃ … 2.2 … and 3.2”; “Against L1₂ … 5 to 7 times low” and “L1₂ comes out below D0₂₃” (260) correctly expose the failure. Summary item 5 still says “within a factor of 2 to 3.” |
| Constant-gap sensitivity confused with DFT-plus-phonon calculation | **Fully as a scenario distinction** | “23 meV/atom above it at all temperatures” versus “that gap plus MACE-MPA-0’s phonon difference” (254–255). Both scenarios are now identified and their arithmetic works. Their being an uncertainty interval does **not** follow. |
| Unsupported attribution entirely to static energy | **Fully** | “The temperature dependence is unvalidated, and it disagrees with DFT” (171) and “I would not use them until a DFT phonon calculation … confirms which is right” (173). |
| Blanket 300–900-fold solubility reduction | **Partly** | The body now specifies “against D0₂₃ at 900 K” and separates DFT from the four potentials (259). Summary item 5 still omits this scope. |
| Mn/Cr energies, exchange reaction and unequal Boltzmann factors | **Fully for the reported energetic test** | “the displaced Zr dissolves in the matrix” (238); “10⁻³ and 10⁻⁵ … before site counts and entropy”; “supports … without establishing it” (240). The newly supplied energies support these qualifications. |
| Small percentage overclaims for Al and L1₂ elasticity | **Fully** | “within 11%” (145) and “within 13%” (185) repair the earlier 10%/12% claims. |
| Database absence treated as experimental absence of ternaries | **Fully** | “A database’s silence is not evidence that no such phase exists” (126). |
| Missing evidence for second potential, polymorphs and partitioning | **Partly** | The added JSON files now support the nine static gaps, second-potential elastic constants and partitioning energies. They still do not supply the claimed zone-boundary frequencies, matched-subset errors, timings or convergence tests. |
| Universal equilibrium-solver threshold | **Fully as a correction of scope** | “with default settings … 25 times off at 3 × 10⁻⁸ **in these cases**” (264) is appropriately case-specific. Reproduction still requires the missing code/version/settings. |

### Thermodynamics, references and interpretation

| Previous correction | Status | Revised text and assessment |
|---|---|---|
| Elemental structures, magnetic states and Materials Project corrections | **Not addressed adequately** | Still only “each potential’s own energies for the elemental ground states” (69). This is the right internal referencing convention, but not the requested documentation, especially for Mn/Cr and functional-specific references. |
| Solvus reaction normalization and ideal configurational entropy | **Partly** | “bulk, stress-free, dilute-limit numbers” (228) is useful. The note still gives only “x = exp(−(ΔE + ΔF_vib)/kT)” (209), without the balanced dissolution reaction, explicit **energy per dissolved solute**, or explaining that ideal matrix configurational entropy is already implicit. |
| Sign, units and scope of CALPHAD sensitivity factor | **Fully** | “with the solution phase unchanged … ΔG per mole of atoms … exp(4ΔG/RT)” under the “dilute-limit relation” (264) supplies the essential restrictions. |
| Formation entropy: elemental-error cancellation is not validation | **Partly** | “errors in the elemental entropies alone amount to 3.9 J/mol/K … not a validation” (156) is correct. Calling that “the calculation’s own uncertainty” overstates a sensitivity comparison; there is no calibrated uncertainty estimate. “Much stiffer” is not, by itself, a vibrational-entropy explanation. |
| Hybrid free energy, zero-point energy and convergence | **Partly** | “DFT … energy at 0 K plus MACE-MPA-0 phonons” (164) is now a diagnostic, not a validated prediction. The static-plus-vibrational subtraction and zero-point convention remain unstated; the decisive phonon differences and dilute-cell phonons remain unvalidated. |
| Configurational disorder, anharmonicity, electronic/magnetic terms, coherency and kinetics | **Partly** | The limits now name all of these (391), and explicitly exclude nanoparticle strain/interface effects (228). But “Left out of **every** free energy” is wrong for the assessed CALPHAD calculations; see below. |
| Established ~23 meV/atom Al₃Zr gap; unexplained 41 meV value | **Partly** | The table now gives calorimetry, Clouet’s LDA and PBE/r2SCAN values, and labels 41 “from the Edison review; unexplained outlier” (87–91). That acknowledges, but does not resolve, the discrepant citation. Do not treat 23 as exact. |
| Clouet already included vibrations; database is not experiment | **Fully** | “DFT energies and a Debye model for the solution’s vibrations” (225) fixes the earlier false attribution. “The database gives 0.043 … calculation 0.12” versus measured 0.083 at.% (223) correctly distinguishes the reference scales. Clouet also did explicit phonons for the ordered compounds, as the revision says. |
| Al₃Sc formation-entropy sign/normalization and experimental-solvus comparison | **Fully for the correction** | “−0.75 k_B per atom … published DFT gives −0.77” (156) removes the misleading unsigned comparison. “comparison with experiment is inconclusive” (224) is appropriately restrained. The 0.04–0.16 at.% interval is a parameter-range illustration, not an experimental confidence interval. |
| Restore Al₃Zr calorimetry and D0₂₃ elastic references; correct Al₃Sc elasticity | **Partly** | “−48.4 and −51.6 kJ/mol of atoms” (123) restores the calorimetry; the D0₂₃ row restores all six elastic references (182). But the Al₃Sc row retains “189, 43, 66 (experiment)” (181), not the experimental values identified in my first report. |
| Replace the outdated Cr₂Zr argument | **Fully for the interpretive correction** | “PBE agrees with the direct measurement and r2SCAN does not”; old −153 came “indirectly from vapour pressures”; “Cr reference energy and its magnetic state … first things to audit” (124). The audit itself is still outstanding. |
| ESPEI, commercial coverage, dopant endmembers and LPBF kinetics | **Partly** | “ESPEI is a fitting tool” (266), “constrain end-members, not ternary interactions or the liquid” (370), and the coverage-first recommendation (367) repair major errors. But the promised decision/experimental-validation gate is still missing. |

### The three required changes

1. **Repair reference evidence — partly.** Cr₂Zr, Clouet, calorimetry and D0₂₃ elasticity are repaired. The Al₃Sc experimental elastic row, reference-state documentation and 41 meV citation remain unresolved.
2. **Use a consistent finite-temperature model — partly.** The scenarios are finally separated, but decisive phonons are not validated and no uncertainty is propagated. “Somewhere between 1.4 and 3 times” (262) is **not** an established bound.
3. **Make allocation decision-driven — partly.** “Before computing anything more, find out what the commercial database already covers” (365) is sensible. There is still no named composition/processing decision, threshold for changing it, or small binary/ternary experimental validation set before expansion.

## 2. Numerical audit of the new results

**Nine-potential polymorph table: supported.** Every L1₂ and D0₂₂ entry agrees with `al3zr_polymorph_gap.json`. There are six negative L1₂ gaps out of nine; the range is −42.8 to +14.0 meV/atom, spanning 56.8. The best gives 14/23 = 61% of the reference gap. This establishes ordering within the three tested structures, not a complete phase-diagram ground-state search.

**Matched-subset errors: unsupported by the supplied files, not demonstrated false.** `formation_energy_summary.json` supplies MACE/PBE **9.4 meV/atom for 120 compounds** and r2SCAN/PBE **38.9 for 69**. Its MACE category with **n = 69** is **“without_Mn_Cr”**, with MAE **8.8**; it is not the matched r2SCAN subset, which includes 20 Mn/Cr compounds. Neither the new **7** nor **37 meV/atom**, nor the resulting “five times” comparison, can be reconstructed without per-entry data or explicit matched statistics.

**Metastable-solvus scenarios: numerically supported, with a provenance qualification.** All concentrations below are at.%:

| T, K | Original assessed L1₂ | Constant ~23 meV gap | Constant-gap/original | Gap plus MACE phonons | Hybrid/original |
|---:|---:|---:|---:|---:|---:|
| 700 | 0.003842 | 0.011713 | 3.049 | ~0.005460 | ~1.421 |
| 900 | 0.041787 | 0.102686 | 2.457 | ~0.046856 | ~1.121 |

The constant case is stored directly. The hybrid is **not** stored as that scenario in `calphad_with_computed_compounds.json`; I reconstructed it using
\[
\Delta g_{\rm hybrid}(T)=\Delta E_{\rm PBE}^{\rm static}+
[\Delta g_{\rm MACE}^{\rm QHA}(T)-\Delta E_{\rm MACE}^{\rm static}],
\]
including zero-point effects once, and the unchanged assessed D0₂₃/matrix baseline. It gives L1₂/D0₂₃ solvus ratios **2.13 at 700 K** and **1.49 at 900 K**. Thus the revised 0.0055, 0.047 and factor 1.4 claims are sound sensitivity arithmetic. The existing stored “MACE … quasi-harmonic” offset is a different scenario and must not be cited as this hybrid’s direct output.

**Second potential: elastic instability supported.** MatterSim gives Zr/Sc \(C_{66}=-2.88/-1.35\) GPa and minimum stiffness eigenvalues **−5.8/−2.7 GPa**. These are genuine instability signals in the fitted elastic results, subject to the acknowledged strain/convergence limitations. Its L1₂ Al₃Zr has \(C_{11}=100.01\), \(C_{12}=85.53\) GPa: soft tetragonal shear, \(C' = 7.24\) GPa, but still **positive** cubic stability criteria. “Almost unstable” is qualitative, not a demonstrated instability. Entropies **56.73/57.28 J/mol-atoms/K** and gaps **−6.24/−35.84 meV/atom at 0/900 K** are supported. The **0.3–0.4 versus 3.8 THz zone-boundary frequencies are not supplied**.

**Partitioning: supported as 0 K exchange energies.** Stored Zr-site/Al-site energies are Mn **1.22075/0.41349**, Cr **0.81044/0.66543**, Sc **−0.25306/1.52590 eV**. I reproduce them within **0.7 meV** from the supercell energies, rounded elemental references and impurity enthalpies, including the displaced Zr’s matrix impurity energy. Thus this is not the arbitrary pure-Zr reservoir problem I previously warned about. Minimum positive energies give **1.05 × 10⁻³ for Mn** and **1.62 × 10⁻⁵ for Cr** at 700 K. These are energetic Boltzmann factors, not full partition coefficients; Zr-site exchange also depends on matrix Zr activity. Site multiplicities, finite-concentration effects and entropy remain necessary.

**Other numerical qualifications:**
- Main-text first-principles solvus ratios check: stable Zr **4.28/3.00 high**, metastable Zr **2.19/1.61 high**, Sc **4.44/3.44 low** at 700/900 K. Summary “1.6 to 4.4” is fair rounding; recommendation “factor of four” is not.
- The QHA database replacement leaves stable solubility **3.22/2.21 times low** and metastable **7.23/4.80 times low** at 700/900 K. Repair the summary’s “2 to 3.”
- The claimed **≤2 meV** 108-to-256-atom convergence cannot be checked: those results are not attached. Even if true, it only covers Zr/Sc impurity energies, not all solutes, substitutions or phonons.

## 3. Remaining wrong or overstated statements

1. **The functional hierarchy survives in summary item 6.** “Matters more than anything else” is not established by disagreement between two functionals. It neither measures error against nature nor bounds magnetic, reference-state, structural or vibrational errors. Report the observed **63.9 meV/atom disagreement**, not a hierarchy of uncertainties.
2. **The two solvus scenarios are not uncertainty bounds.** Replace “somewhere between 1.4 and 3 times” (262) with “these two scenarios give … at 700 K.” Clouet’s explicit harmonic phonons support nearly equal vibrational free energies, but do not prove an exactly constant gap “at all temperatures” (figure caption, 166). Modern converged phonons test that approximation; they do not settle anharmonicity, coherency or experimental solvi by themselves.
3. **Al₃Sc’s experimental elastic row is still wrong relative to the cited correction.** Gupta et al., Table 1, give experimental-derived **182.6, 45.9, 68.4 GPa**, versus DFT **184.59, 42.03, 73.23**. Against that experiment, MACE errors are **−13.5%, +29.7%, +9.4%**, not the stated −15%/+40%. Identify and justify another primary reference if retaining a different experimental set.
4. **“Left out of every free energy” (391) is false.** It conflates the standalone atomistic approximation with assessed CALPHAD functions, which include solution interactions and, by the note’s own account, magnetic parameters. Scope the omissions by model; ideal configurational entropy is already in the dilute exponential.
5. **A constrained cluster expansion does not establish the physical coherency mechanism.** “The coherent constraint is what favours L1₂ in the matrix” (287) overinterprets fixed-cell energies and a model that misses D0₂₃ by 30 meV/atom. Demonstrating that requires a defined matrix lattice constraint, converged strained-phase energies/misfit and, for nanoparticles, interfaces—not this fit alone.
6. **The recommendation overpromises transferability and software reach.** Fine-tuning on pure Al₃Zr polymorphs does not validate Sc/Ti/Hf substitutions (369); include dopant environments. Commercial coverage does not by itself decide whether validation is “needed at all” (367). Nor does equilibrium Thermo-Calc/Scheil alone handle the listed LPBF kinetics (372): specify the kinetic models and measurements. Liquids and interfaces are not intrinsically beyond atomistics, only beyond this demonstrated calculation set.
7. **Keep demonstration limits distinct from requirements.** “For DFT: a VASP licence … and a cluster” (34) contradicts the later open-code alternatives. GPU, cluster, MongoDB and “hours each” are implementation/performance choices, not established scientific prerequisites. Also retain the table’s precise “liquid first appears” wording rather than treating that onset automatically as the compound’s melting point or assigning its discrepancy uniquely to one cause.

## 4. Can the lab now use the recommendation?

**Yes, for a bounded validation pilot; no, as an already established quantitative allocation rule.** I support atomate2 as an execution layer, screening with appropriately caveated potentials, checking actual database coverage first, and postponing additional agent infrastructure.

Before committing beyond that pilot, I would require:

- **Repair the evidence package:** provide matched per-entry errors, the hybrid scenario calculation, reference-state/magnetic/correction conventions and the missing phonon/convergence outputs; fix the summary and elastic-reference regressions above.
- **Define a decision gate:** identify the composition or ageing/processing choice that changes between the solvus scenarios. Allocate DFT to the free-energy differences that actually change that choice; do not automatically rank a full polymorph/dopant benchmark ahead of matrix thermodynamics, coherency or kinetics.
- **Validate before expanding:** check the commercial assessment’s evidence, converge decisive static/phonon differences and dilute-cell effects, and compare a small binary/ternary set with suitable measured solvi, phase constitution and precipitation response. Carry model sensitivities through to the decision rather than calling two scenarios confidence bounds.

### Sources rechecked

- Clouet, Sanchez and Sigli (2002), *Physical Review B* **65**, 094105, §III.B/Table VIII and metastable-solubility discussion. https://doi.org/10.1103/PhysRevB.65.094105
- Gupta et al. (2021), *Materials* **14**, 1837, Table 1. https://doi.org/10.3390/ma14081837

### Analytical decisions

- I distinguish unsupported attachment-level claims from demonstrated numerical errors; missing raw data are not proof that a calculation is wrong.
- I use stored equilibrium concentrations for the CALPHAD scenarios and the supplied fitted concentrations for the standalone-solvus comparison, without conflating them.
- I reconstruct the hybrid only as an unchanged-baseline dilute-limit sensitivity calculation, not a new CALPHAD assessment or a measured-solvus prediction.

