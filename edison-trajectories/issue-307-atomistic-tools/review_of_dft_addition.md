# Edison ANALYSIS: review_of_dft_addition

- Task ID: `88bff186-9de2-4d79-a7ef-5b79cf6d6075`
- Status: success
- Submitted: 2026-12-01 23:19 UTC
- Fetched for issue 307 (atomate2, DataBridge, MatClaw, AtomisticSkills)

## Query

You refereed two earlier versions of the attached technical note (README.md); your second report is attached as review_of_revision.md. Since then the note gained a section 9, 'A DFT check on the runner': static PBE calculations with the open-source code GPAW (plane waves, 500 eV, Marzari-Vanderbilt smearing 0.1 eV, two k-point densities, Materials Project geometries, no relaxation) of D0_23, L1_2 and D0_22 Al3Zr, fcc Al and hcp Zr, with a control on Al3Sc. The two scripts and the result files are attached. Summary item 3, recommendation step 3, the needs table and the limits were changed to match, and your second report's wording corrections were applied.

Please check only what is new or changed, as a sceptical referee:
1. Do the numbers in section 9 match the JSON files (gaps, formation energies, run times)?
2. Is the DFT setup adequate for the claim made: a 27 meV/atom L1_2 - D0_23 difference stated as consistent with the literature 23 meV/atom, and a formation energy within 1 meV/atom of Materials Project? Consider the cutoff, smearing, k-point convergence between two grids for cells of different shape, the unrelaxed geometries, PAW datasets and the Zr semicore states. Say which of these could move the gap by more than a few meV/atom and whether the note's caveats cover them.
3. Is the conclusion drawn from it sound: that the 0 K energies need neither a licence nor a cluster, and that the first DFT target should therefore be the phonons of L1_2 and D0_23?
4. Is any statement in the summary, the recommendation or the limits now inconsistent with section 9 or with the rest of the note? Were the seven statements you flagged as wrong or overstated in your second report corrected? Quote any that remain.
Be specific and brief.

## Answer

## Verdict

**The new calculations support feasibility and the correct ordering—not the claim that the 0 K energies are “done.”** I would accept “consistent with the literature” but not imply convergence to a few meV/atom or independently established sub-meV accuracy.

### 1. Numerical check

The section 9 table rounds the JSON values correctly:

| k-point density | L1₂ − D0₂₃ | D0₂₂ − D0₂₃ | D0₂₃ formation energy | Sum of recorded times |
|---|---:|---:|---:|---:|
| 6 | 26.79 | 26.11 | −486.7 | 773.4 s = 12.89 min |
| 8 | 27.19 | 25.83 | −486.6 | 1604.0 s = 26.73 min |

Energies are meV/atom. From the rounded atomic energies in `dft_gpaw_al3sc.json`, I obtain **−456.16 meV/atom** for L1₂ Al₃Sc formation and **89.34 meV/atom** for D0₂₂ − L1₂: both match the text.

The formation energies differ from the **quoted** Materials Project values by less than 1 meV/atom. However, the attached summaries do not supply the underlying Materials Project entries/settings to independently audit that comparison. The times are sums of recorded calculator timings, not independently measured end-to-end workflow times.

One factual error remains:
> “Almost all of it was the 8-atom D0₂₃ cell, which needs the most k-points.”

D0₂₃ takes **81–82%** of the recorded time, but does **not** have the most k-points. At density 8, Al has 10,648 full-zone points versus D0₂₃’s 3,042; D0₂₂ has 1,002 irreducible points versus D0₂₃’s 826. Runtime is not explained by point count alone.

### 2. Is the setup adequate?

**Adequate as a static PBE cross-check; inadequate as a precision benchmark.** The gap changes by only **0.40 meV/atom** between the two grids, which is encouraging. The remaining qualifications are:

| Issue | Referee assessment |
|---|---|
| **500 eV cutoff** | A reasonable starting point, not a convergence test. Residual basis errors could exceed a few meV/atom; test the **gap**, not just absolute energies, at higher cutoffs. Section 9 does not acknowledge this missing test. |
| **0.1 eV cold smearing** | Conventional, but smearing and k-point sampling must be tested together. A few-meV effect cannot be excluded without reducing the width on sufficiently dense grids. This caveat is missing. Also, the script comment “extrapolated to zero smearing” is misleading: GPAW’s Marzari–Vanderbilt implementation uses an extrapolation factor of **zero**, not a width-to-zero convergence test ([implementation](https://gpaw.readthedocs.io/_modules/gpaw/occupations.html)). |
| **Two k-point densities** | Sensible reciprocal-space density sampling accommodates different cell sizes, but does not equalize integration errors across differently shaped Brillouin zones. Both meshes are Γ-centred; report the actual mesh dimensions and add a denser check. The observed 0.40 meV change makes a large residual less likely, not impossible. The existing caveat is fair. |
| **Unrelaxed MP geometries** | These are already PBE-relaxed inputs, not arbitrary structures, so large corrections are not inevitable. Nevertheless, code/setup-dependent stresses, volumes and internal coordinates could shift the gap by several meV/atom or more. The caveat is present, but attributing the 4 meV discrepancy to geometry is untested speculation. |
| **PAW datasets / Zr semicore** | The scripts leave datasets implicit, and the JSON records neither releases nor valence configurations. Importantly, GPAW’s documented default Zr setup has **12 valence electrons, including 4s and 4p semicore**—do not presume these were omitted ([Zr setup](https://gpaw.readthedocs.io/setups/Zr.html)). Confirm the actual files used, and compare with MP’s actual VASP setup. Dataset/frozen-core differences can exceed a few meV/atom; their magnitude here is unmeasured. The present caveats omit this. |

GPAW can select setup files from several locations, so defaults alone do not establish provenance ([dataset documentation](https://gpaw.readthedocs.io/setups/setups.html)). Al₃Sc is a useful control, but does not validate Zr-specific transferability. Likewise, excellent formation-energy agreement can involve cancellation with elemental-reference errors; it does not certify the polymorph gap.

Replace **“It reproduces the published gap”** with **“It recovers the ordering and gives a gap consistent with the published scale.”** Treat the sub-meV formation-energy agreement as an observed coincidence/agreement, not demonstrated accuracy.

### 3. Does the recommendation follow?

**No licence or cluster is necessary for these small static calculations: supported.** That is a useful result, not a general resource guarantee.

But:
> “The 0 K energies are done”

is premature. First do the inexpensive cutoff/smearing/mesh checks, identify the PAW files, and relax the two structures consistently. **Then phonons are the sensible next major DFT target**, conditional on the decision gate already stated in the recommendation.

> “they need supercells of a hundred atoms or more”
> “which is a cluster job”

remain too categorical. Supercell size requires convergence; density-functional perturbation theory offers another route. A cluster is practical for throughput, not a scientific prerequisite. Phonons test the disputed vibrational contribution; they do not alone settle every finite-temperature contribution or the real precipitate solvus.

### 4. Wording corrections and remaining inconsistencies

Of the seven earlier objections, **1–6 are now addressed**: functional disagreement is qualified; scenarios are not bounds; elasticity references are expanded; omissions are scoped by model; factors are corrected; and the constrained calculation no longer establishes coherency causation.

**I also correct my earlier elasticity objection:** Gupta’s Table 1 really does list **both** experimental sets, including 189/43/66. The revised wording and error ranges are defensible ([Gupta et al., 2021](https://doi.org/10.3390/ma14081837)). The newly supplied matched-subset statistics also support the rounded 7/37 meV claims.

**Objection 7 is only partly corrected:** substitution-specific validation and GPU convenience are fixed, but the categorical cluster requirement survives in section 9, recommendation 3 and the needs table.

Other remaining inconsistencies:

- Summary 1: **“It ran every calculation here”** is now false of atomate2: section 9 explicitly uses jobflow plus a direct GPAW launcher.
- Limits: **“Convergence was checked only where it failed visibly (the phonon supercell size)”** ignores the new k-point test. Rewrite the convergence inventory explicitly.
- Recommendation 4: **“much larger DFT calculations than step 3’s energies”** is a stale comparison: step 3 now requests phonons.
- Summary 5: **“lowers the predicted Zr solubility by a factor of 200 or more”** still needs the temperature and stable/metastable scope specified, rather than a general statement.

A reproducibility defect in the new driver also needs fixing: with the documented relative `--workdir dft`, it passes `dft/...` paths while setting `cwd=dft`, yielding effective `dft/dft/...` paths. Resolve the work directory before launching. Cached outputs can hide this defect; it does not itself invalidate the recorded energies.

**Verification limits:** I audited the attachments and scripts, not a fresh GPAW run; raw logs, PAW files and input geometries were not attached. My extractable calculations are in [the numerical audit](third_referee_review/numerical_audit.json).

**Analytical decisions**
- I distinguish agreement with quoted reference numbers from independently verified accuracy.
- I use changes in energy differences—not full-zone or irreducible point counts—as convergence evidence.
- I retain the staged phonon recommendation, but insert static-convergence and provenance checks before it.
