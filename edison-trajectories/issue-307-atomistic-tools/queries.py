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
