"""Edison Scientific queries for issue 307 (atomate2, MatClaw, AtomisticSkills, Databridge).

Each entry: key -> (job type, query text). `submit.py` submits them and writes
`edison-tasks.json`; `fetch.py` waits for and saves the answers and artifacts.
"""

CONTEXT = (
    "Context: a university lab designs aluminium alloys for laser powder bed fusion (LPBF) "
    "with a CALPHAD-first pipeline (pycalphad with open databases, and Thermo-Calc TCAl with "
    "its Additive Manufacturing module) feeding Bayesian optimization over composition and "
    "process parameters, followed by in-house ultrasonic atomization, LPBF and mechanical "
    "testing. Target families are Al-Zr and Al-Mn-Cr-Zr (Sc-free, critical-mineral-lean "
    "alternatives to Al-Mg-Sc-Zr 'Scalmalloy'), plus Cu-Cr-Zr. A known weakness: open Al "
    "databases (for example MatCalc mc_al and COST507) lack assessed Al-Mn-Zr and Al-Cr-Zr "
    "ternaries, so quaternary predictions are binary extrapolations, and the metastable "
    "phases that matter under rapid solidification (L1_2 Al3Zr against the stable D0_23, "
    "the supersaturated fcc solid solution, Al6Mn, Al12Mn, Al7Cr/Al45Cr7 and quasicrystal "
    "approximants) are poorly described. "
)

QUERIES = {
    "dft_mlip_to_calphad": (
        "LITERATURE_HIGH",
        CONTEXT
        + "We are evaluating whether automated first-principles workflows (atomate2/jobflow "
        "with VASP) and universal machine-learned interatomic potentials (MACE-MP-0, "
        "MACE-MPA-0, MACE-OMAT, CHGNet, MatterSim, SevenNet, ORB, eSEN/UMA, GRACE) run "
        "through the same workflows can supply thermodynamic data that improves these CALPHAD "
        "predictions. Review the literature (2015-2026) and answer:\n"
        "1. Which first-principles quantities are established inputs to CALPHAD assessments "
        "(0 K formation enthalpies of compounds and sublattice end-members, SQS mixing "
        "enthalpies of solid solutions, phonon/quasiharmonic and anharmonic free energies, "
        "liquid enthalpies from ab initio MD), and which tools automate the hand-off (ESPEI, "
        "DFTTK, pycalphad, PyZentropy, ATAT, kawin and others)? Give concrete examples for "
        "Al-based systems, and any for Al-Zr, Al-Mn, Al-Cr, Al-Sc, Mn-Zr, Cr-Zr, Al-Mn-Zr, "
        "Al-Cr-Zr and Cu-Cr-Zr.\n"
        "2. How accurate are universal MLIPs relative to DFT for those quantities in metallic "
        "alloys and intermetallics: formation energies and hull distances, the energy "
        "ordering of competing structures (for example L1_2 / D0_22 / D0_23 trialuminides), "
        "elastic constants, phonons and vibrational free energies, stacking-fault and "
        "antiphase-boundary energies, dilute solution enthalpies, liquid structure and "
        "melting points? Report quantitative error figures and the benchmarks they come from "
        "(Matbench Discovery, MDR phonon benchmark, CHIPS-FF, MLIP Arena and others), known "
        "failure modes (potential-energy-surface softening, magnetic Mn and Cr, liquids far "
        "from the training distribution), and whether fine-tuning fixes them and at what "
        "data cost.\n"
        "3. What published examples compute alloy phase diagrams or free energies with MLIPs "
        "or DFT (thermodynamic integration, nested sampling, ATAT or PhaseForge with MLIPs, "
        "calphy, cluster expansion with Monte Carlo), and how do they compare with assessed "
        "CALPHAD descriptions?\n"
        "4. For LPBF-specific needs (metastable solubility extension, L1_2 precipitate "
        "stability and coarsening, interfacial energies, solute diffusivities of Zr, Mn, Cr "
        "and Sc in Al, solidification-cracking susceptibility), which atomistic outputs feed "
        "precipitation and solidification models (Kampmann-Wagner numerical models, "
        "TC-PRISMA, kawin, phase field), and how reliable are they?\n"
        "5. For a small group with no dedicated DFT specialist and limited HPC, what is the "
        "most defensible, highest-value subset of these calculations to adopt first, what "
        "validation should accompany it, and what should be left to commercial CALPHAD "
        "databases? Give a prioritized list with expected accuracy and cost.",
    ),
    "agentic_atomistic_tools": (
        "LITERATURE_HIGH",
        CONTEXT
        + "LLM agent frameworks for computational materials science appeared in 2025-2026, "
        "including MatClaw (Zhang and Yakobson, arXiv:2604.02688; a code-first agent that "
        "drives pymatgen, ASE, atomate2 and jobflow-remote on HPC), AtomisticSkills (MIT "
        "Learning Matter group, arXiv:2605.24002; about 100 skills and MCP tool servers for "
        "coding agents such as Claude Code, covering MLIPs, DFT, cluster expansion, CALPHAD, "
        "phase diagrams and melting points), and related systems (LLaMP, ChatDFT, DREAMS, "
        "VASPilot, Masgent, El Agente, Aitomia, 'Materials research with a general-purpose "
        "agent' arXiv:2611.15451, NVIDIA ALCHEMI toolkit skills, Matlantis skills, and "
        "others). Review the literature and answer:\n"
        "1. What do the papers report about reliability on thermodynamics and phase-stability "
        "tasks (convex hulls, formation energies, phase diagrams, free energies, melting "
        "points): benchmark scores, error and hallucination rates, cost and wall time, and "
        "comparison with expert-written workflows?\n"
        "2. Which failure modes are documented (inconsistent functionals or pseudopotentials, "
        "unconverged settings, MLIPs used out of domain, silent unit errors, fabricated "
        "results), and which guardrails are recommended (skills and tool schemas, provenance "
        "stores, validation against reference data, human checkpoints)?\n"
        "3. What evidence exists that such agents add value in alloy design or CALPHAD "
        "workflows specifically (agents driving pycalphad, Thermo-Calc, ESPEI or alloy "
        "phase-diagram tools)?\n"
        "4. How do workflow libraries with built-in provenance (atomate2/jobflow, AiiDA, "
        "pyiron) compare with agent-written scripts for reproducibility and auditability?\n"
        "5. For a self-driving alloy lab, where is an agentic atomistic tool worth adopting "
        "in the next 12 months, and where is it not? Be specific about tasks, required "
        "infrastructure (HPC, DFT licences, GPUs, API keys) and the validation each needs.",
    ),
    "reference_values_al_zr_mn_cr_sc": (
        "LITERATURE_HIGH",
        "We are benchmarking universal machine-learned interatomic potentials against "
        "reference data for aluminium alloy thermodynamics and need a table of literature "
        "reference values, each with its source, method (experiment: calorimetry, EMF, "
        "ultrasonic; or DFT: functional, code) and uncertainty where reported. Please "
        "compile:\n"
        "1. Formation enthalpies (kJ per mole of atoms, and eV/atom) of Al3Zr (D0_23, and "
        "metastable L1_2 and D0_22), Al2Zr, Al3Zr2, AlZr, Al3Sc (L1_2), Al2Sc, AlSc, Al6Mn, "
        "Al12Mn, Al11Mn4, Al4Mn, Al8Mn5, Al7Cr / Al45Cr7 / Al13Cr2, Al11Cr2, Al4Cr, Al8Cr5, "
        "AlCr2, Mn2Zr (C14) and Cr2Zr (C14, C15, C36): experimental values and DFT values, "
        "noting where PBE and r2SCAN or experiment disagree (for example for Cr2Zr and "
        "Mn-containing compounds, and the role of the magnetic reference state of Cr and "
        "alpha-Mn).\n"
        "2. The energy difference between L1_2 and D0_23 Al3Zr at 0 K from DFT, and how "
        "vibrational free energy changes it with temperature (does the D0_23 phase remain "
        "stable up to melting; published phonon or quasiharmonic results).\n"
        "3. Dilute heats of solution (impurity or solution enthalpies) of Zr, Sc, Mn, Cr, "
        "Ti, V, Fe, Ni, Cu, Mg, Si and Zn in fcc Al from DFT (for example Wolverton and "
        "Ozolins 2006) and from experiment or CALPHAD assessments, with the reference state "
        "used.\n"
        "4. Equilibrium and metastable solvus data for Zr (against D0_23 and L1_2 Al3Zr), Sc "
        "(against L1_2 Al3Sc), Mn (against Al6Mn) and Cr (against Al7Cr) in fcc Al: maximum "
        "solid solubility, the temperature dependence (apparent solution enthalpy and excess "
        "entropy from ln x against 1/T), and first-principles predictions of the same "
        "(including the vibrational entropy contribution).\n"
        "5. Single-crystal elastic constants C11, C12, C44 (GPa) and lattice parameters of "
        "fcc Al, L1_2 Al3Sc and L1_2 Al3Zr, and C_ij of D0_23 Al3Zr, from experiment and "
        "DFT.\n"
        "6. Coherent interfacial energies of Al / L1_2 Al3Sc and Al / L1_2 Al3Zr ((100), "
        "(110), (111)) and impurity diffusion parameters (D0, Q) of Zr, Sc, Mn and Cr in Al.\n"
        "Give numbers, not ranges without sources, and flag values that are disputed.",
    ),
    "precedent_mlip_calphad": (
        "PRECEDENT",
        "Has anyone used a universal (foundation) machine-learned interatomic potential, such "
        "as MACE-MP, CHGNet, M3GNet, MatterSim, SevenNet, ORB, eSEN/UMA or GRACE, instead of "
        "or alongside DFT, to generate the thermochemical input (formation enthalpies, mixing "
        "enthalpies, vibrational free energies) for a CALPHAD assessment or thermodynamic "
        "database (through ESPEI, ATAT/PhaseForge, Thermo-Calc PARROT or similar) of an "
        "aluminium-based or other metallic binary or ternary system, and validated the "
        "resulting phase diagram against experiment?",
    ),
}

# An ANALYSIS task with files attached; submitted by submit_review.py.
REVIEW_FILES = [
    "atomistic-workflow-tools/README.md",
    "atomistic-workflow-tools/results/formation_energy_summary.json",
    "atomistic-workflow-tools/results/phase_properties.json",
    "atomistic-workflow-tools/results/solutes_summary.json",
    "atomistic-workflow-tools/results/calphad_with_computed_compounds.json",
    "atomistic-workflow-tools/results/calphad_reference.json",
    "edison-trajectories/thermocalc_3b_calphad_strategy_full.md",
]

QUERIES["review_of_results"] = (
    "ANALYSIS",
    "You are reviewing a technical note written for the principal investigator of a "
    "university lab that designs aluminium alloys for laser powder bed fusion (Al-Zr and "
    "Al-Mn-Cr-Zr, with Al-Sc as the reference). The note (README.md) reports calculations "
    "run with atomate2 and universal machine-learned interatomic potentials on a CPU-only "
    "CI runner, a test of feeding computed energies into an open CALPHAD database through "
    "ESPEI and pycalphad, and an assessment of four tools (atomate2, DataBridge, MatClaw, "
    "AtomisticSkills). The JSON files are the result files the note's tables were generated "
    "from. The last file is the lab's earlier CALPHAD strategy.\n\n"
    "Act as a sceptical expert referee in computational thermodynamics and CALPHAD. Please:\n"
    "1. Check the note's numerical claims against the attached JSON files and list any that "
    "the data do not support, are mis-stated, or are stated with more confidence than the "
    "data allow. Quote the claim and the numbers.\n"
    "2. Check the physics and the reasoning: the formation-energy referencing, the "
    "quasi-harmonic formation entropies, the dilute-limit solvus expression "
    "x = exp(-(dE + dF_vib)/kT), the relation that a change dG in the Gibbs energy of Al3Zr "
    "multiplies the solubility by exp(4 dG / RT), the construction 'DFT energy difference at "
    "0 K plus potential phonons', and the partitioning energies. Point out errors, missing "
    "terms (configurational, anharmonic, electronic, magnetic, coherency strain) and whether "
    "each omission could change a conclusion.\n"
    "3. Compare the key reference values the note relies on with the literature you know: "
    "the L1_2 - D0_23 energy difference of Al3Zr, the Zr and Sc solvus in Al, the formation "
    "enthalpy and vibrational formation entropy of Al3Sc and Al3Zr, the elastic constants, "
    "and the Cr2Zr formation enthalpy. Say where the note is wrong or out of date.\n"
    "4. Judge the recommendations: are they the right priorities for this lab, is anything "
    "important missing, and is any recommendation not supported by the evidence in the note?\n"
    "5. List the three most important changes you would require before this note is used "
    "to decide where the lab spends effort.\n"
    "Be specific and concise. Do not summarize the note back.",
)

# A second ANALYSIS task: re-review of the note after it was revised in response
# to review_of_results. Submitted with `python submit_review.py review_of_revision`.
REVISION_FILES = [
    "atomistic-workflow-tools/README.md",
    "edison-trajectories/issue-307-atomistic-tools/review_of_results.md",
    "atomistic-workflow-tools/results/formation_energy_summary.json",
    "atomistic-workflow-tools/results/al3zr_polymorph_gap.json",
    "atomistic-workflow-tools/results/phase_properties.json",
    "atomistic-workflow-tools/results/solutes_summary.json",
    "atomistic-workflow-tools/results/calphad_with_computed_compounds.json",
    "atomistic-workflow-tools/results/partitioning/partitioning_MACE-MPA-0.json",
]

QUERIES["review_of_revision"] = (
    "ANALYSIS",
    "You previously refereed a technical note for a university lab that designs aluminium "
    "alloys for laser powder bed fusion. Your report is attached as review_of_results.md. "
    "The note (README.md) has been revised in response; the JSON files are the result files "
    "its tables were generated from.\n\n"
    "Act as the same sceptical referee in computational thermodynamics and CALPHAD. Please:\n"
    "1. For each of the corrections and the three required changes in your first report, say "
    "whether the revision addresses it fully, partly or not at all, quoting the revised text.\n"
    "2. Check the revised numerical claims against the attached JSON files, especially the "
    "new ones: the nine-potential Al3Zr polymorph table, the matched-subset error (MACE-MPA-0 "
    "against PBE on the 69 compounds that have r2SCAN values), the two metastable-solvus "
    "scenarios (a constant 23 meV/atom gap against that gap plus the potential's phonon "
    "difference), the second potential's elastic instabilities, and the partitioning "
    "energies. List any that the data do not support.\n"
    "3. Identify any statement in the revision that is still wrong, overstated, or newly "
    "wrong, including in the summary and the recommendation.\n"
    "4. Say whether the recommendation is now a defensible basis for deciding where the lab "
    "spends effort, and what, if anything, must still change.\n"
    "Be specific and concise. Do not summarize the note back.",
)

# A third ANALYSIS task: a narrow check of what was added after the second review.
# Submitted with `python submit_review.py review_of_dft_addition`.
DFT_ADDITION_FILES = [
    "atomistic-workflow-tools/README.md",
    "edison-trajectories/issue-307-atomistic-tools/review_of_revision.md",
    "atomistic-workflow-tools/results/dft_gpaw_al3zr.json",
    "atomistic-workflow-tools/results/dft_gpaw_al3sc.json",
    "atomistic-workflow-tools/results/al3zr_polymorph_gap.json",
    "atomistic-workflow-tools/results/formation_energy_summary.json",
    "atomistic-workflow-tools/scripts/gpaw_static.py",
    "atomistic-workflow-tools/scripts/dft_al3zr_gap.py",
]

QUERIES["review_of_dft_addition"] = (
    "ANALYSIS",
    "You refereed two earlier versions of the attached technical note (README.md); your "
    "second report is attached as review_of_revision.md. Since then the note gained a "
    "section 9, 'A DFT check on the runner': static PBE calculations with the open-source "
    "code GPAW (plane waves, 500 eV, Marzari-Vanderbilt smearing 0.1 eV, two k-point "
    "densities, Materials Project geometries, no relaxation) of D0_23, L1_2 and D0_22 "
    "Al3Zr, fcc Al and hcp Zr, with a control on Al3Sc. The two scripts and the result "
    "files are attached. Summary item 3, recommendation step 3, the needs table and the "
    "limits were changed to match, and your second report's wording corrections were "
    "applied.\n\n"
    "Please check only what is new or changed, as a sceptical referee:\n"
    "1. Do the numbers in section 9 match the JSON files (gaps, formation energies, run "
    "times)?\n"
    "2. Is the DFT setup adequate for the claim made: a 27 meV/atom L1_2 - D0_23 difference "
    "stated as consistent with the literature 23 meV/atom, and a formation energy within "
    "1 meV/atom of Materials Project? Consider the cutoff, smearing, k-point convergence "
    "between two grids for cells of different shape, the unrelaxed geometries, PAW datasets "
    "and the Zr semicore states. Say which of these could move the gap by more than a few "
    "meV/atom and whether the note's caveats cover them.\n"
    "3. Is the conclusion drawn from it sound: that the 0 K energies need neither a licence "
    "nor a cluster, and that the first DFT target should therefore be the phonons of L1_2 "
    "and D0_23?\n"
    "4. Is any statement in the summary, the recommendation or the limits now inconsistent "
    "with section 9 or with the rest of the note? Were the seven statements you flagged as "
    "wrong or overstated in your second report corrected? Quote any that remain.\n"
    "Be specific and brief.",
)
