# Edison ANALYSIS: review_of_revision

- Task ID: `21e30736-8e8a-4f0e-a82f-d78f53b1fb07`
- Status: success
- Submitted: 2026-12-01 22:01 UTC
- Fetched for issue 307 (atomate2, DataBridge, MatClaw, AtomisticSkills)

## Query

You previously refereed a technical note for a university lab that designs aluminium alloys for laser powder bed fusion. Your report is attached as review_of_results.md. The note (README.md) has been revised in response; the JSON files are the result files its tables were generated from.

Act as the same sceptical referee in computational thermodynamics and CALPHAD. Please:
1. For each of the corrections and the three required changes in your first report, say whether the revision addresses it fully, partly or not at all, quoting the revised text.
2. Check the revised numerical claims against the attached JSON files, especially the new ones: the nine-potential Al3Zr polymorph table, the matched-subset error (MACE-MPA-0 against PBE on the 69 compounds that have r2SCAN values), the two metastable-solvus scenarios (a constant 23 meV/atom gap against that gap plus the potential's phonon difference), the second potential's elastic instabilities, and the partitioning energies. List any that the data do not support.
3. Identify any statement in the revision that is still wrong, overstated, or newly wrong, including in the summary and the recommendation.
4. Say whether the recommendation is now a defensible basis for deciding where the lab spends effort, and what, if anything, must still change.
Be specific and concise. Do not summarize the note back.

## Answer

## Verdict

**The revision is substantially better. I would now support a small, staged validation programme—not a broad dopant campaign or an asserted correction to the real metastable solvus.** All three required changes are **partly**, rather than fully, satisfied.

My [complete point-by-point report](second_referee_review/second_referee_report.md) quotes the revision against every previous correction. The [numerical audit](second_referee_review/numerical_audit.json) contains extractable calculations and input hashes. I checked all six JSON files; the missing scripts, per-entry data, database and convergence outputs limit verification to summary-level consistency.

## 1. Disposition of the previous corrections

| Previous correction | Status | Revised text and remaining issue |
|---|---|---|
| Compare functional/potential errors on matched compounds; acknowledge training overlap | **Partly** | “On those same 69 … within 7 meV/atom of PBE”; “many … were in its training data.” The caveat is right; the new matched statistics are not supplied. |
| Correct first-principles solvus accuracy | **Fully in the main result** | “within a factor of 1.6 to 4.4” is supported. Recommendation 5 regresses to “within a factor of four.” |
| Separate stable/metastable errors after QHA replacement | **Partly** | “2.2 … and 3.2,” versus “5 to 7 times low,” and “L1₂ comes out below D0₂₃” correctly expose the failure. The summary still says “2 to 3.” |
| Separate constant-gap and DFT-plus-phonon scenarios | **Fully as a scenario distinction** | The table distinguishes “23 meV/atom … at all temperatures” from “that gap plus … phonon difference.” Their arithmetic works; they are not uncertainty bounds. |
| Withdraw attribution entirely to static energy | **Fully** | “The temperature dependence is unvalidated, and it disagrees with DFT.” |
| Scope the large solubility reductions | **Partly** | The body now specifies “against D0₂₃ at 900 K”; the summary remains overgeneralized. |
| Supply partitioning evidence, reactions and distinct Mn/Cr factors | **Fully for the energetic test** | “the displaced Zr dissolves in the matrix”; “10⁻³ and 10⁻⁵ … before site counts and entropy.” These are supported. |
| Repair small percentage overclaims | **Fully** | “within 11%” for Al and “within 13%” for Al/L1₂ elasticity repair the earlier claims. |
| Do not infer experimental phase absence from database absence | **Fully** | “A database’s silence is not evidence that no such phase exists.” |
| Supply missing numerical evidence | **Partly** | Added files support nine static gaps, MatterSim elasticity and partitioning. Matched errors, zone-boundary frequencies and 256-atom convergence remain unavailable. |
| Remove universal solver threshold | **Fully as a scope correction** | “25 times off at 3 × 10⁻⁸ **in these cases**” is appropriately case-specific. |
| Document elemental structures, magnetic states and energy corrections | **Not adequately addressed** | “elemental ground states” does not provide the requested reference-state documentation. |
| Explain dissolution normalization, ideal entropy and hybrid/ZPE conventions | **Partly** | “bulk, stress-free, dilute-limit” helps, but the balanced reaction, energy **per dissolved solute**, implicit ideal configurational entropy and explicit zero-point convention remain unstated. |
| Qualify formation-entropy agreement and missing physics | **Partly** | “not a validation” is correct. Elemental-error sensitivity is not a calibrated uncertainty; “Left out of every free energy” incorrectly includes assessed CALPHAD functions. |
| Repair literature evidence | **Partly overall** | Clouet’s vibrations, Cr₂Zr calorimetry, Al₃Zr calorimetry, D0₂₃ elasticity and Al₃Sc entropy are repaired. The Al₃Sc experimental elastic row remains wrong relative to the cited correction; 41 meV remains an “unexplained outlier.” |
| Repair ESPEI and effort-allocation reasoning | **Partly** | “ESPEI is a fitting tool,” coverage-first checks and endmember limitations are sensible. A decision threshold and small experimental validation set are still missing. |

**The three required changes:** reference evidence **partly** repaired; consistent finite-temperature modelling **partly** achieved; decision-driven allocation **partly** achieved. Naming unresolved phonons is progress, but does not validate them or propagate their uncertainty.

## 2. Numerical checks of the new claims

### Supported

- **Nine-potential table:** every L1₂ and D0₂₂ entry matches `al3zr_polymorph_gap.json`. Six L1₂ gaps are negative; the range is **−42.8 to +14.0 meV/atom**, spanning **56.8**. The best recovers **61%** of 23 meV/atom. This is ordering among the tested structures, not a complete ground-state search.
- **Both solvus scenarios:** the revised arithmetic is sound:

| T, K | Original assessed L1₂, at.% | Constant gap, at.% | Factor over original | Gap + MACE phonons, at.% | Factor over original |
|---:|---:|---:|---:|---:|---:|
| 700 | 0.003842 | 0.011713 | 3.049 | ~0.005460 | ~1.421 |
| 900 | 0.041787 | 0.102686 | 2.457 | ~0.046856 | ~1.121 |

The constant case is stored directly. **The hybrid case is not stored as that scenario**: I reconstructed it from the static-gap correction plus MACE’s QHA-minus-static difference, with the assessed matrix/D0₂₃ baseline unchanged. Thus 0.0055 and 0.047 at.% are supported sensitivity calculations, not separately verified CALPHAD executions.

- **MatterSim instabilities:** Zr/Sc have \(C_{66}=-2.88/-1.35\) GPa and minimum stiffness eigenvalues **−5.8/−2.7 GPa**. These support instability in the fitted elastic results. L1₂ Al₃Zr is soft but **still elastically stable**: \(C'=(C_{11}-C_{12})/2=7.24\) GPa. The **0.3–0.4 versus 3.8 THz** zone-boundary frequencies are not supplied.
- **Partitioning energies:** Mn Zr-site/Al-site **1.22075/0.41349**, Cr **0.81044/0.66543**, Sc **−0.25306/1.52590 eV** match the table. I reconstruct them within **0.7 meV** from rounded inputs, including the displaced Zr’s matrix impurity energy. Minimum positive energies give **1.05 × 10⁻³** and **1.62 × 10⁻⁵** at 700 K. These are energetic Boltzmann factors—not full partition coefficients.

### Not supported by the attachments

**The matched-subset 7 and 37 meV/atom claims cannot be checked.** The supplied summary contains MACE/PBE **9.4 over 120 compounds** and r2SCAN/PBE **38.9 over 69**. MACE’s other **n = 69** category is *without Mn/Cr*, with error **8.8**—not the matched r2SCAN subset, which includes 20 Mn/Cr compounds. Supply per-entry results or explicit matched statistics before retaining “five times more closely.”

The **≤2 meV 108-to-256-atom convergence** claim also lacks attached results. Even if correct, it covers Zr/Sc impurity energies, not all substitutions or phonons.

## 3. Statements still wrong or overstated

1. **“The choice of DFT functional matters more than anything else here.”** Still unjustified. Functional disagreement is not an error estimate against nature or a bound on magnetic, reference-state or vibrational errors.
2. **“Somewhere between 1.4 and 3 times.”** These are two scenarios at 700 K, not demonstrated bounds. Clouet’s explicit harmonic phonons support nearly equal vibrational free energies; they do not prove an exactly constant gap at all temperatures.
3. **Al₃Sc experimental elasticity remains misreferenced.** Gupta et al., Table 1, give **182.6, 45.9, 68.4 GPa**, not “189, 43, 66.” MACE errors against that experiment are **−13.5%, +29.7%, +9.4%**, not −15%/+40%.
4. **“Left out of every free energy.”** False for the assessed CALPHAD calculations, which contain solution interactions and magnetic parameters. Scope omissions by model. Ideal configurational entropy is already implicit in the dilute-solvus exponential.
5. **Summary/recommendation regressions:** QHA stable-solvus deficits are **3.22 and 2.21**, not strictly “2 to 3”; standalone accuracy reaches **4.44**, not “four.”
6. **“The coherent constraint is what favours L1₂.”** A fixed-cell cluster expansion that misses D0₂₃ by 30 meV/atom does not establish the physical coherency mechanism.
7. **Recommendation overreach:** pure-Al₃Zr fine-tuning does not validate Sc/Ti/Hf substitutions; commercial coverage does not remove validation needs; equilibrium Thermo-Calc/Scheil does not itself supply LPBF kinetics. GPU/cluster/MongoDB requirements and “hours each” are implementation choices or unverified timings, not scientific prerequisites.

## 4. What must still change before allocating substantial effort?

I support atomate2, cautious screening, checking commercial coverage first and postponing additional agent infrastructure. Before expansion, I require:

- **An auditable evidence package:** matched errors, reference-state/magnetic conventions, explicit hybrid calculation and missing phonon/convergence outputs.
- **A decision gate:** identify the composition or processing choice that changes between scenarios; calculate the quantities that actually change that choice rather than automatically commissioning broad benchmarks.
- **Validation before expansion:** converge decisive free-energy differences and compare a small binary/ternary set with suitable measured solvi, phase constitution and precipitation response.

**Analytical decisions**
- I distinguish missing evidence from demonstrated numerical errors.
- I keep stored equilibrium values separate from Arrhenius-fit values.
- I treat the reconstructed hybrid as an unchanged-baseline sensitivity calculation, not a new assessment or experimental prediction.
