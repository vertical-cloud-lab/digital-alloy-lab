# atomate2, DataBridge, MatClaw and AtomisticSkills for the alloy workflows

This note answers [issue 307](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/307): what these four tools are, which of them run today, and whether they help with the thermodynamics and phase stability of the proposal's alloy families (Al-Zr and Al-Mn-Cr-Zr, with Al-Sc as the reference). Everything was installed and run in one six-hour GitHub Actions session on 1 December 2026, with four Edison Scientific literature reviews alongside and three Edison reviews of this note.

Three terms used throughout:

- A **potential** is a universal machine-learned interatomic potential (MACE, MatterSim, SevenNet, CHGNet): a model trained on DFT data that returns energies and forces for any composition, thousands of times faster than DFT.
- **PBE** and **r2SCAN** are two approximations (functionals) used in DFT. The Materials Project publishes energies from both, and the potentials here were trained on PBE data.
- **L1₂** and **D0₂₃** are two crystal structures of Al₃Zr. L1₂ is the metastable form that precipitates coherently in the aluminium matrix and strengthens the alloy; D0₂₃ is the equilibrium phase.

## Summary

1. **atomate2 is the one to adopt.** It ran every potential-based calculation here from one Python API with no database server: relaxations, elastic constants, phonons and quasi-harmonic free energies. The same workflows drive VASP on a cluster, which is the part the lab cannot do yet.
2. **Potentials run through atomate2 give useful first answers, on a free CI runner.** With MACE-MPA-0:
   - formation energies are within 9 meV/atom, on average, of the DFT data the potential was trained to reproduce, over 120 compounds;
   - the entropy of formation of Al₃Zr comes out at −9.3 J/mol/K, against −8.8 in the assessed CALPHAD database;
   - the solvus of Zr and Sc in aluminium, from energies and phonons, lands within a factor of 1.6 to 4.4 of the assessed one between 700 and 900 K.

   None of these is validated against experiment here. A second potential run the same way fails badly (section 2).
3. **They get the central Al-Zr question wrong.** DFT and a calorimetric measurement both put the metastable L1₂ form of Al₃Zr 23 meV/atom above the stable D0₂₃ form. Nine potentials give values from −43 to +14 meV/atom. Six of them predict the wrong equilibrium phase, and the best recovers 60% of the gap. That difference needs DFT, and DFT is within reach: a first check with an open-source code gave the right ordering and 27 meV/atom on this runner in 13 minutes (section 9).
4. **Where the open CALPHAD database looks wrong.** It puts L1₂ only 8 meV/atom above D0₂₃. With 23 instead, the metastable Zr solubility at 700 K is three times higher (0.012 against 0.004 at.%), if the gap does not change with temperature. Published DFT phonons say it barely does; MACE-MPA-0's phonons say it shrinks, which would cut the factor to 1.4. These are two scenarios, not error bounds. The disagreement is unresolved, and a DFT phonon calculation would settle it.
5. **Computed data refines an assessed database; it does not replace one.** Swapping 0 K compound energies into the open database lowers the predicted Zr solubility at 900 K by a factor of 200 or more, for the stable and the metastable solvus alike. Adding the phonon entropy brings the stable solvus back within a factor of 2.2 to 3.2.
6. **For Mn and Cr compounds, two DFT functionals disagree far more than the best potential differs from the one it was trained on.** PBE and r2SCAN differ by 64 meV/atom on the 20 such compounds that have both; MACE-MPA-0 is within 8 of PBE on the same 20. That is a disagreement between methods, not an error bar against experiment. For Cr₂Zr, PBE (−32 meV/atom) agrees with 2024 calorimetry (−34 ± 39) and the published r2SCAN value (+169) does not.
7. **The agent tools are a mixed bag for us.** AtomisticSkills is usable now, as a library of procedures for an agent like this one. MatClaw needs an API key and a cluster and contains nothing about alloys. DataBridge and forumai-sim are not public.

An independent Edison review of the first draft changed items 3, 4 and 6, and two further reviews tightened the wording; see [What Edison's literature reviews add](#what-edisons-literature-reviews-add).

What I recommend, and what it needs from the lab, is under [Recommendation](#recommendation).

## The tools

| Tool | What it is | Licence, version read | Ran here? | What it needs that we lack |
|---|---|---|---|---|
| [atomate2](https://github.com/materialsproject/atomate2) | A library of about 240 workflow builders on [jobflow](https://github.com/materialsproject/jobflow): VASP, CP2K, FHI-aims, ABINIT, Q-Chem, JDFTx, LAMMPS, OpenMM, and potentials. It powers the Materials Project. | BSD-3-Clause-LBNL, 0.1.7 | Yes. Every potential-based workflow below ran with `run_locally`, no database server. | For its DFT workflows: a supported code (VASP needs a licence; ABINIT and CP2K are open) and, beyond small cells, a cluster. |
| DataBridge | The data layer of FORUM-AI, the system in Anubhav Jain's MRS talk (EN09.03.01): automatically generated agent skills that give one lookup interface across dozens of materials datasets. | No public code. A hosted service (version 0.5.0) answers at `databridge.forum-ai.org` and refuses requests without a key. | No. | A key from the FORUM-AI group. |
| forumai-sim | The simulation half of the same talk (MT03.06.03): a LangChain agent on atomate2 that runs VASP and over twenty potentials. | No public code found. | No. | Availability. |
| [mp-mcp](https://github.com/forum-ai/mp-mcp) | The one public FORUM-AI piece: a Materials Project server and skill for Claude Code and other agents. | LBNL BSD-style, 0.4.0 | Not run. | `MP_API_KEY`. |
| [MatClaw](https://github.com/cz2014/MatClaw) (Rice) | An agent that writes and runs Python in persistent kernels against pymatgen, ASE and atomate2, and submits cluster jobs through jobflow-remote ([arXiv:2604.02688](https://arxiv.org/abs/2604.02688)). | MIT per its README, 0.1.0, last commit 2026-08-25 | Installed. Its offline tests pass: 363 passed, 8 skipped. No live run. | An LLM API key. For real calculations: a cluster, SSH key, MongoDB and VASP. |
| [MatClaw](https://github.com/DingyangLyu/MatClaw) (unrelated project, same name) | A container-based agent whose README lists 240 skills, with Quantum ESPRESSO and LAMMPS in the image. | Apache-2.0, last commit 2026-10-25 | Read only. | An LLM API key and a container runtime. |
| [AtomisticSkills](https://github.com/learningmatter-mit/AtomisticSkills) (MIT Learning Matter) | 133 skills and 10 tool servers that a coding agent such as Claude Code loads: potentials, DFT input and parsing, cluster expansion, CALPHAD plots, phonons, melting points ([arXiv:2605.24002](https://arxiv.org/abs/2605.24002)). | MIT, 2.0.0, last commit 2026-11-24 | Yes. I used its skills directly, as the agent. | `MP_API_KEY` for its database, stability and phase-diagram skills; `HF_TOKEN` for the UMA potential; a GPU for molecular dynamics. |

DataBridge was identified from the MRS Fall 2026 program, not from the talk itself. I did not try to get past the key on the hosted service.

## What ran on the runner

Everything below ran on a standard GitHub-hosted runner: 4 virtual cores (2 physical), 15 GB RAM, no GPU, six-hour limit.

**Installs took under ten minutes.** [`install_envs.sh`](scripts/install_envs.sh) builds six environments, five with `uv` and CPU-only PyTorch: atomate2 with MACE; atomate2 with CHGNet, SevenNet, MatterSim and ORB; pycalphad with ESPEI and scheil; AtomisticSkills (its own `cpu` and `mlip` environments, 9 GB together); MatClaw; and, from conda-forge, the DFT code GPAW. The potentials need two environments because their `e3nn` pins conflict, which is also why atomate2 splits its optional dependencies into separate groups.

**Speed and memory on this CPU**, for one energy, force and stress evaluation of fcc Al ([`mlip_speed.py`](scripts/mlip_speed.py), [results](results/speed/)):

| Potential | ms per atom | Peak memory at 256 atoms |
|---|---:|---:|
| MatterSim-1M | 2 | 1.3 GB |
| CHGNet | 5 | 4.4 GB |
| MatterSim-5M | 6 | 2.4 GB |
| SevenNet-0 | 6 to 8 | 1.9 GB |
| MACE-MP-0, MACE-MPA-0, MACE-OMAT-0 (medium, float64) | 23 | 3.0 GB |
| SevenNet-MF-ompa | 51 to 83 | 7.5 GB |

That sets what fits: relaxations, elastic constants, equations of state and phonons on cells up to about 400 atoms. Melting points, liquids and large disordered cells need a GPU.

**Nothing ran out of memory.** Each potential run went under a cgroup memory cap of 6 to 9 GB ([`capped.sh`](scripts/capped.sh)), with 8 GB of extra swap as a cushion. The CALPHAD and DFT runs were not capped; GPAW reports 1.2 GB of wave-function and projector storage for its largest cell here. The binding limit was the two physical cores, not RAM.

**Reference data without an API key.** Materials Project's OPTIMADE endpoint returns structures and, in a `_mp_stability` field, the PBE and r2SCAN formation energies and hull distances. [`fetch_mp_optimade.py`](scripts/fetch_mp_optimade.py) pulled all 171 entries with up to three of Al, Zr, Mn, Cr, Sc and Cu ([`mp_reference.json`](results/mp_reference.json), CC BY 4.0). The 162 with at most 60 atoms are the benchmark set.

### 1. Formation energies and phase stability against DFT

Each of the 162 structures was relaxed (cell and positions) with atomate2's `ForceFieldRelaxMaker` ([`a2_relax_benchmark.py`](scripts/a2_relax_benchmark.py)). Formation energies use each potential's own energies for the elemental reference structures, and are compared with Materials Project PBE values ([`analyze_formation_energies.py`](scripts/analyze_formation_energies.py)). Errors are in meV/atom.

The reference structures are the ones on Materials Project's PBE hull: fcc Al (mp-134), hcp Zr (mp-131), hcp Sc (mp-67), bcc Cr (mp-90), α-Mn in its 29-atom cell (mp-35) and fcc Cu (mp-30). The DFT values are Materials Project's `gga_gga+u` formation energies; its +U and composition corrections apply to compounds with certain anions, so none enters for these intermetallics. Those calculations are spin-polarized. The potentials take no magnetic input (CHGNet predicts moments), so whatever magnetic state the training data had for Cr, Mn and their compounds is built in.

| Potential | Compounds | Mean abs. error | Without Mn or Cr | With Mn or Cr | Largest error | PBE-stable phases also stable in the potential | Other phases it calls stable |
|---|---:|---:|---:|---:|---:|---:|---:|
| MACE-MPA-0 | 120 | 9 | 9 | 10 | 89 | 44 of 46 | 6 |
| MatterSim-5M | 120 | 23 | 22 | 24 | 327 | 36 of 46 | 14 |
| SevenNet-0 | 120 | 30 | 19 | 44 | 161 | 37 of 46 | 22 |
| CHGNet | 120 | 55 | 49 | 62 | 179 | 28 of 46 | 28 |
| r2SCAN against PBE (DFT against DFT) | 69 | 39 | 29 | 64 | 201 | | |

The last row is the disagreement between two DFT functionals on the 69 compounds Materials Project has computed with both. On those same 69, MACE-MPA-0 is within 7 meV/atom of PBE, and 37 from r2SCAN (the `matched_r2scan_subset` entries of [`formation_energy_summary.json`](results/formation_energy_summary.json)). **So MACE-MPA-0 reproduces PBE about five times more closely than a second DFT functional does.** That measures how well a potential reproduces the functional it was trained on. It is not accuracy against experiment, and many of these structures were in its training data.

![Two bar charts. Top: mean absolute formation-energy error against PBE is 9 meV/atom for MACE-MPA-0, 23 for MatterSim-5M, 30 for SevenNet-0 and 55 for CHGNet, against 39 between the r2SCAN and PBE functionals. Bottom: the energy of L1₂ Al₃Zr above D0₂₃ is +23 meV/atom from calorimetry and from two DFT studies, +27 from the DFT run in this session and +41 in another study, +8 in the open CALPHAD database, and between −43 and +14 for nine potentials, six of them negative.](figures/formation_energy_and_al3zr_ordering.png)

**The Al₃Zr polymorphs are where the potentials fail.** L1₂ is the coherent, metastable precipitate that strengthens Al-Zr alloys; D0₂₃ is the equilibrium phase. Energies above D0₂₃, in meV/atom:

| Source | L1₂ | D0₂₂ |
|---|---:|---:|
| Calorimetry (Desch et al., as quoted by Clouet 2002) | +23.0 | |
| DFT, LDA (Clouet 2002) | +23.3 | +22.9 |
| DFT, PBE (Materials Project) | +22.9 | +24.9 |
| DFT, PBE (GPAW, run in this session; section 9) | +27.2 | +25.8 |
| DFT, r2SCAN (Materials Project) | +21.2 | +33.3 |
| DFT, PBE (Huang 2019, from the Edison review; unexplained outlier) | +41 | |
| ORB-v3 (conservative, MPtrj and Alexandria) | +14.0 | +24.8 |
| SevenNet-MF-ompa | +11.9 | +20.9 |
| MACE-MPA-0 | +5.3 | +10.3 |
| MatterSim-5M | −1.9 | +16.9 |
| MatterSim-1M | −9.4 | +10.8 |
| CHGNet | −10.5 | +10.5 |
| MACE-OMAT-0 | −27.3 | +30.6 |
| MACE-MP-0 | −28.5 | +31.8 |
| SevenNet-0 | −42.8 | +37.4 |

The five potentials not in the benchmark table above were run on the small Al-Zr cells only ([`polymorph_gap.py`](scripts/polymorph_gap.py), [`al3zr_polymorph_gap.json`](results/al3zr_polymorph_gap.json)).

The nine span 57 meV/atom on a 23 meV/atom question, and training on more data does not fix it: MACE-OMAT-0, trained on the far larger OMat24 set, is worse here than MACE-MPA-0. The ranking of close polymorphs cannot be read off a potential.

**Key compounds**, formation energy in meV/atom. The CALPHAD column is the formation enthalpy at 298 K in the MatCalc open database (section 5). Experimental values are from the Edison reviews; I checked the Al₃Zr and Cr₂Zr ones in the source papers.

| Compound | CALPHAD | Experiment | DFT PBE | DFT r2SCAN | MACE-MPA-0 | MatterSim-5M | SevenNet-0 | CHGNet |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Al₃Zr, D0₂₃ | −449 | −502 ± 13 and −535 ± 12 | −487 | −531 | −476 | −499 | −492 | −539 |
| Al₃Zr, L1₂ | −440 | | −464 | −510 | −471 | −501 | −535 | −550 |
| Al₂Zr | −478 | | −538 | −615 | −535 | −552 | −550 | −585 |
| Al₃Sc, L1₂ | −435 | −451 | −455 | −479 | −449 | −467 | −460 | −468 |
| Al₁₂Mn | −100 | | −99 | −77 | −96 | −65 | −102 | −128 |
| Al₆Mn | −184 | | −174 | −137 | −176 | −149 | −195 | −240 |
| Al₁₁Mn₄ | −245 | | −277 | −266 | −256 | −262 | −293 | −304 |
| Al₄₅Cr₇ (Al₇Cr) | −131 | | −117 | −93 | −105 | −103 | −150 | −175 |
| Mn₂Zr, C15 | −191 | | −187 | n/a | −184 | −195 | −210 | −203 |
| Cr₂Zr, C15 | not in the database | −34 ± 39 | −32 | +169 | −40 | −58 | −115 | −90 |

Four things to read from it:

- **The open database's Al₃Zr is less stable than calorimetry says.** The two most precise measurements (Meschel and Kleppa; Maciąg 2018) give −48.4 and −51.6 kJ/mol of atoms, older ones −41 to −49, against −43.3 in the database. PBE and MACE-MPA-0 sit between the database and the measurements.
- **For Cr₂Zr, PBE agrees with the direct measurement and r2SCAN does not.** Cui et al. (2024) measured −3.3 ± 3.8 kJ/mol of atoms by calorimetry and computed −4.2 with DFT. The much more negative −153 meV/atom in older tables came indirectly from vapour pressures above 1400 K. The r2SCAN value Materials Project publishes is 200 meV/atom away from the measurement. I have not traced why; the Cr reference energy and its magnetic state are the first things to audit. Entries like it are a large part of why the two functionals disagree so much on Mn and Cr compounds.
- **Al-rich Al-Mn and Al-Cr compounds agree between PBE and the assessed database within about 30 meV/atom.** r2SCAN is further from the assessed values for three of the four.
- **Materials Project has no ternary compound in the Al-rich corner.** It holds three Al-Mn-Zr and four Al-Cr-Zr entries, none with more than 50 at.% Al. One (Zr₃Mn₈Al) is on the PBE hull. The Al-Cr-Zr ones are at least 65 meV/atom above it in PBE and at least 53 in MACE-MPA-0. A database's silence is not evidence that no such phase exists; a structure search or a look at the experimental literature would be needed to say more.

**Cu-Cr-Zr, the proposal's second family, got only this benchmark.** Materials Project has 12 Cu-Zr compounds within the size limit, and MACE-MPA-0 is within 10 meV/atom of PBE on them (15 at worst). It has one Cu-Cr entry and one Cu-Cr-Zr entry, both far above the hull, as expected for a system where Cu and Cr do not form compounds, and the Cr₂Zr Laves phases discussed above. Cu₅Zr, one of the phases usually credited with strengthening these alloys, is 10 meV/atom above the PBE hull and on the MACE-MPA-0 one. No finite-temperature, solute or CALPHAD work was done for this system; the MatCalc file is an aluminium database.

Not finished in the session: ORB-v3 (17 of 162 structures) and the older MACE-MP-0 (107 of 162). I stopped both to free the processor for the runs below, and their partial results are not in the repository.

### 2. Finite-temperature properties

atomate2's `ForceFieldQhaMaker` relaxes a phase, strains it to eight volumes, computes phonons at each, and returns the quasi-harmonic Gibbs energy, thermal expansion, bulk modulus and heat capacity. `ElasticMaker` fits the elastic tensor from strained cells ([`a2_phase_properties.py`](scripts/a2_phase_properties.py), [`analyze_phase_properties.py`](scripts/analyze_phase_properties.py)). Results for MACE-MPA-0 at 300 K, with 240- to 400-atom phonon supercells:

| Phase | Volume, Å³/atom | Volumetric thermal expansion, 10⁻⁶/K | Bulk modulus, GPa | C_p, J/mol/K | Entropy, J/mol/K |
|---|---:|---:|---:|---:|---:|
| fcc Al | 16.81 | 62 | 80 | 24.4 | 31.2 |
| fcc Al, experiment (standard handbook values) | 16.60 | 69 | 76 | 24.2 | 28.3 |
| hcp Zr | 23.60 | 16 | 103 | 24.6 | 45.6 |
| hcp Sc | 24.48 | 20 | 48 | 23.8 | 33.8 |
| Al₃Zr, D0₂₃ | 17.44 | 41 | 104 | 23.0 | 25.5 |
| Al₃Zr, L1₂ | 17.46 | 49 | 100 | 23.3 | 27.0 |
| Al₃Zr, D0₂₂ | 17.41 | 39 | 102 | 22.9 | 25.6 |
| Al₃Sc, L1₂ | 17.56 | 43 | 85 | 23.1 | 25.7 |

Aluminium is within 11% of experiment on every column. The entropies of the elements are too high (Al by 10%; Zr by about 17% against the handbook value of 39.0), the known tendency of these potentials to make lattices slightly too soft.

**Formation quantities of the compounds**, from the same runs:

| Compound | ΔH_f at 300 K, kJ/mol of atoms | ΔS_f at 300 K, J/mol/K | Same two numbers in the assessed database |
|---|---:|---:|---:|
| Al₃Zr, D0₂₃ | −45.5 | −9.3 | −43.3 and −8.8 |
| Al₃Zr, L1₂ | −45.0 | −7.9 | −42.5 and −8.5 |
| Al₃Zr, D0₂₂ | −44.6 | −9.3 | not in the database |
| Al₃Sc, L1₂ | −43.0 | −6.2 | −42.0 (enthalpy) |

The large negative entropy of formation in the assessed database is physical: the compounds are much stiffer than the elements. For Al₃Sc the computed −6.2 J/mol/K is −0.75 k_B per atom, and published DFT gives −0.77 (Asta and Ozoliņš 2001, from the Edison review). The agreement for Al₃Zr is looser than it looks: the potential's errors in the elemental entropies alone amount to 3.9 J/mol/K in this subtraction, so −9.3 against −8.8 is agreement within the calculation's own uncertainty, not a validation.

**L1₂ against D0₂₃ with temperature.** G(L1₂) − G(D0₂₃) in meV/atom:

| Source | 0 K | 300 K | 600 K | 900 K |
|---|---:|---:|---:|---:|
| Assessed CALPHAD (MatCalc open database) | | +7.3 | +6.4 | +5.5 |
| MACE-MPA-0 alone | +3.7 | +0.5 | −4.4 | −10.0 |
| DFT (PBE) energy at 0 K plus MACE-MPA-0 phonons | +21.3 | +18.1 | +13.2 | +7.6 |

![Line chart of the Gibbs energy of L1₂ Al₃Zr minus D0₂₃ against temperature. A level line marks 23 meV/atom, the value from DFT and calorimetry, which DFT phonons indicate holds at all temperatures. The assessed database falls from 7 to 5 meV/atom between 300 and 1000 K. MACE-MPA-0 alone starts at 4 and crosses zero near 330 K. The DFT energy at 0 K combined with MACE-MPA-0 phonons starts at 21 and falls to 7 at 950 K.](figures/al3zr_l12_minus_d023.png)

With the potential alone, L1₂ becomes the stable phase above about 330 K, which contradicts experiment. Two things are wrong or unproven:

- **The 0 K energy difference is wrong**: 5 meV/atom against 23 from DFT and calorimetry.
- **The temperature dependence is unvalidated, and it disagrees with DFT.** MACE-MPA-0's phonons lower L1₂ by 14 meV/atom between 0 and 900 K. Clouet et al. (2002) computed phonons for both structures with DFT and found the same vibrational free energy for the two, which means a gap that stays near 23 meV/atom.

The third row and the orange curve show what MACE-MPA-0's phonons would imply if the 0 K energy were corrected: the DFT static difference, plus the potential's quasi-harmonic difference minus its own static difference, so zero-point energy enters once. I would not use them until a DFT phonon calculation, or a potential fine-tuned on these two structures, confirms which is right. Such a hybrid (DFT for the energy difference, a potential for its temperature dependence) is attractive because the phonon part costs hundreds of CPU-hours in DFT and minutes here, but this case shows the phonon part needs its own check.

**Elastic constants** in GPa, MACE-MPA-0 against the references the Edison review collected:

| Phase | C₁₁ | C₁₂ | C₄₄ | Reference C₁₁, C₁₂, C₄₄ |
|---|---:|---:|---:|---|
| fcc Al | 115 | 65 | 29 | 107, 61, 28 (experiment, 300 K) |
| Al₃Zr, L1₂ | 168 | 74 | 73 | 176, 66, 73 (DFT, PBE) |
| Al₃Sc, L1₂ | 158 | 60 | 75 | 183, 46, 68 and 189, 43, 66 (two experimental sets in Gupta 2021); 185, 42, 73 (DFT, PBE) |
| Al₃Zr, D0₂₃ | 204 | 82 | 84 | 209, 71, 87 (experiment, in Clouet 2002). Also C₁₃ = 63, C₃₃ = 206, C₆₆ = 116, against 49, 208 and 102 |
| Al₃Zr, D0₂₂ | 218 | 102 | 83 | none sought. Also C₁₃ = 38, C₃₃ = 193, C₆₆ = 151 |

Al and L1₂ Al₃Zr are within 13% of the references, and D0₂₃ Al₃Zr within 16% except C₁₃ (28% high). Al₃Sc is worse: C₁₁ is 13 to 16% low and C₁₂ 30 to 40% high, depending on which of the two experimental sets is used.

**The second potential fails this test outright.** MatterSim-5M, run through the same flows, has a better formation-energy error than two of the other potentials, yet:

- it makes hcp Zr and hcp Sc mechanically unstable (C₆₆ = −3 and −1 GPa; for Zr, experiment has it above 40), with entropies at 300 K of 57 J/mol/K for both, against 39.0 and 34.6 measured;
- it gives L1₂ Al₃Zr C₁₁ = 100 and C₁₂ = 86 GPa, a lattice that is still stable but very soft in shear, with a softest zone-boundary phonon of 0.3 to 0.4 THz where MACE-MPA-0 has 3.8 THz (from a direct phonopy check during the session, not stored in the result files);
- it puts L1₂ below D0₂₃ at every temperature, by 6 meV/atom at 0 K and 36 at 900 K.

Elastic and vibrational properties differ far more between potentials than energies do, and a leaderboard rank on energies says little about them.

### 3. Solutes in aluminium and the solvus

**Impurity enthalpies.** One solute atom in a 108-atom fcc Al cell, relaxed, relative to the pure elements ([`a2_dilute_solutes.py`](scripts/a2_dilute_solutes.py)), in eV per solute atom:

| Solute | MACE-MPA-0 | MatterSim-5M | | Solute | MACE-MPA-0 | MatterSim-5M |
|---|---:|---:|---|---|---:|---:|
| Zr | −1.32 | −1.07 | | Fe | −0.37 | −0.45 |
| Ti | −1.24 | −0.93 | | Cu | −0.08 | −0.12 |
| Sc | −1.09 | −0.83 | | Mg | +0.10 | +0.09 |
| Mn | −0.46 | −0.34 | | Si | +0.42 | +0.37 |
| Cr | −0.15 | −0.17 | | Hf, Er, V, Co, Ni, Zn | not run | −0.75, −0.40, −0.40, −0.77, −0.77, +0.07 |

For Sc the DFT value in the Edison review is −1.09 eV relative to fcc Sc (about −1.05 relative to hcp). MACE-MPA-0 gives −1.09; MatterSim-5M is 0.2 eV off.

**The solvus from first principles.** How much solute dissolves is set by the reaction that moves one solute atom from its precipitate into solution: Al₃X + (N − 4) Al → Al(N−1)X, with N = 108 here. ΔE and ΔF_vib are per dissolved solute atom, zero-point energy is inside ΔF_vib, and the ideal entropy of mixing is what turns them into a mole fraction. [`a2_solvus_first_principles.py`](scripts/a2_solvus_first_principles.py) runs atomate2's `PhononMaker` on the three phases involved (the 108-atom solute cell, pure Al and the compound) and evaluates x = exp(−(ΔE + ΔF_vib)/kT).

| Potential | Reaction | ΔE, eV | ΔS_vib at 900 K, k_B | x at 900 K, energies only, at.% | With phonons, at.% | Assessed CALPHAD, at.% |
|---|---|---:|---:|---:|---:|---:|
| MACE-MPA-0 | Zr from D0₂₃ Al₃Zr | 0.58 | +0.60 | 0.054 | 0.095 | 0.032 |
| MACE-MPA-0 | Zr from L1₂ Al₃Zr | 0.56 | −0.01 | 0.071 | 0.067 | 0.042 |
| MACE-MPA-0 | Sc from L1₂ Al₃Sc | 0.71 | +1.37 | 0.011 | 0.041 | 0.14 |
| MatterSim-5M | Zr from D0₂₃ Al₃Zr | 0.93 | +5.51 | 0.0006 | 0.16 | 0.032 |
| MatterSim-5M | Zr from L1₂ Al₃Zr | 0.94 | +3.62 | 0.0006 | 0.021 | 0.042 |
| MatterSim-5M | Sc from L1₂ Al₃Sc | 1.04 | +3.66 | 0.0002 | 0.006 | 0.14 |

![Three line charts of solute dissolved in fcc Al against temperature from 600 to 930 K on a logarithmic axis. For Zr against D0₂₃ Al₃Zr and against L1₂ Al₃Zr, MACE-MPA-0 lies two to four times above the assessed CALPHAD curve. For Sc against L1₂ Al₃Sc it lies three to four times below with phonons and thirteen times below with energies only.](figures/solvus_zr_sc.png)

- **MACE-MPA-0 is within a factor of 1.6 to 4.4 of the assessed solvus between 700 and 900 K.** Against the database it is 3.0 to 4.3 times high for Zr from D0₂₃, 1.6 to 2.2 times high for Zr from L1₂, and 3.4 to 4.4 times low for Sc.
- **The assessed database is not the experiment.** For Zr the measured maximum solubility is 0.083 at.% at 934 K. The database gives 0.043 there and this calculation 0.12, so the two straddle the measurement.
- **For Sc the comparison with experiment is inconclusive.** Solvus fits in the literature give 0.61 to 0.72 eV with 1.4 k_B, which spans 0.04 to 0.16 at.% at 900 K. MACE-MPA-0's 0.71 eV and 1.37 k_B, 0.04 at.%, sit at the low end of that range.
- **Phonons matter, and are the weak point.** They raise the computed Sc solubility four times. Clouet et al. (2002), with DFT energies and a Debye model for the solution's vibrations, obtained 0.0016 at.% Zr at the peritectic, 50 times below the measurement, and had to fit the solution's entropy to experiment. Explicit phonons of the solute cell, as here, are the more direct route, but they come from a potential whose phonons are unvalidated.
- **The second potential does not confirm the first.** MatterSim-5M's dissolution energies are 0.3 eV higher and its vibrational entropies 2 to 5 k_B higher. The two errors partly cancel, but neither number is credible (section 2 shows why). One potential agreeing with an assessment is not validation of the method.
- The same energies for Mn from Al₆Mn (0.77 eV) and Cr from Al₄₅Cr₇ (0.63 eV) compare with solvus slopes of 0.71 and 0.54 eV in the assessed database.
- These are bulk, stress-free, dilute-limit numbers for one solute atom in 108 (0.93 at.%). The energies are converged with cell size: in a 256-atom cell the Zr and Sc impurity enthalpies change by 2 meV or less ([results](results/solutes_256_atoms/)). The phonon part was not repeated at that size. Coherency strain and interface energy, which shift the solvus of nanometre precipitates, are not included.

**Do Mn and Cr dissolve in the Al₃Zr precipitate?** The open database assumes not. [`a2_partitioning.py`](scripts/a2_partitioning.py) moves one solute atom from the Al matrix onto a site of a 108-atom L1₂ Al₃Zr cell (MACE-MPA-0, eV; positive means it stays in the matrix):

| Solute | Onto a Zr site | Onto an Al site |
|---|---:|---:|
| Mn | +1.22 | +0.41 |
| Cr | +0.81 | +0.67 |
| Sc (control) | −0.25 | +1.53 |

The two reactions are an exchange with the matrix: the solute leaves the Al matrix, takes a Zr site, and the displaced Zr dissolves in the matrix; or it takes an Al site, and the displaced Al joins the matrix.

Sc goes onto the Zr sublattice, as in the known Al₃(Sc,Zr) precipitates. Mn and Cr are rejected by at least 0.4 and 0.7 eV, Boltzmann factors of about 10⁻³ and 10⁻⁵ at 700 K before site counts and entropy. That supports the database's assumption without establishing it: Mn and Cr energetics carry the largest DFT uncertainty, and the potential has no explicit magnetism.

### 4. Computed energies into CALPHAD

[`thermocalc_3b_calphad_strategy_full.md`](../edison-trajectories/thermocalc_3b_calphad_strategy_full.md) ruled ESPEI out because no assessed datasets exist for Al-Zr, Al-Mn, Mn-Zr or Cr-Zr. This tests whether computed data fills that gap, on the Al-Zr compounds.

[`espei_alzr.py`](scripts/espei_alzr.py) writes ESPEI datasets from a table of formation energies (and, where quasi-harmonic results exist, enthalpies and entropies against temperature) and runs ESPEI's parameter generation, which returns G = a + bT for each of the eleven Al-Zr compounds. [`calphad_with_computed_compounds.py`](scripts/calphad_with_computed_compounds.py) swaps those into the open MatCalc database, leaving the liquid and the solid solutions as assessed, and recomputes the Zr solvus.

| Compound energies from | Al₃Zr a, kJ/mol | b, J/mol/K | Zr in Al at 900 K against D0₂₃, at.% | Against L1₂, at.% | Ratio L1₂ to D0₂₃ at 700 K | Liquid first appears at the Al₃Zr composition, K |
|---|---:|---:|---:|---:|---:|---:|
| The database as assessed | −43.3 | +8.8 | 0.032 | 0.042 | 1.5 | 1820 |
| DFT (PBE), 0 K only | −47.0 | 0 | 0.00006 | 0.0002 | 4.6 | above 2300 |
| MACE-MPA-0, 0 K only | −46.0 | 0 | 0.0001 | 0.0001 | 1.4 | above 2300 |
| MACE-MPA-0 with quasi-harmonic entropy for Al₃Zr | −45.8 | +9.9 | 0.014 | 0.009 | 0.7 | 1500 |
| Assessed D0₂₃, with L1₂ placed 23 meV/atom above it at all temperatures | −43.3 | +8.8 | 0.032 | 0.10 | 4.6 | 1820 |
| Assessed D0₂₃, with L1₂ placed by that gap plus MACE-MPA-0's phonon difference | −43.3 | +8.8 | 0.032 | 0.047 | 2.1 | 1820 |
| Assessed D0₂₃, with L1₂ placed by MACE-MPA-0 (0 K) | −43.3 | +8.8 | 0.032 | 0.041 | 1.4 | 1820 |

- **The plumbing works.** Computed numbers go through ESPEI into a database that pycalphad reads, in a few seconds.
- **0 K energies alone are unusable.** Without the entropy term the compound is too stable at temperature: the solubility against D0₂₃ at 900 K drops by a factor of 500 with the DFT energies and 300 to 7,000 with the four potentials', and Al₃Zr no longer melts below 2300 K.
- **With the phonon entropy the stable solvus is in the right range, and the metastable one is not.** Against D0₂₃ the solubility is within a factor of 2.2 of the assessed value at 900 K and 3.2 at 700 K. Against L1₂ it is 5 to 7 times low, and L1₂ comes out below D0₂₃, because the potential's ordering error goes in with its energies. Melting is 320 K too low, which reflects mixing a computed compound with a liquid that was fitted to a different one.
- **The use I would defend is the fifth row.** Keep every assessed parameter and use first-principles data for a difference the database describes poorly. With the measured and DFT gap of 23 meV/atom, the metastable solvus sits 4.6 times above the stable one at 700 K instead of 1.5 times, and the metastable solubility there is 0.012 at.% instead of 0.004. Clouet et al. (2002) found a ratio of 3.3 at 934 K from first principles, where this construction gives 3.1.
- **The sixth row is the open question.** If MACE-MPA-0's phonon difference were right, the ratio at 700 K would be 2.1 and the metastable solubility 0.0055 at.%, only 1.4 times the database's. So the two scenarios put the correction to the database at 1.4 and 3 times. They are not bounds. Published DFT phonons favour the larger, though they show nearly equal vibrational free energies rather than proving the gap constant.

One numerical warning: with default settings, pycalphad's equilibrium solver agreed with the dilute-limit relation down to a mole fraction of 3 × 10⁻⁷ and was 25 times off at 3 × 10⁻⁸ in these cases. The table therefore uses the dilute-limit relation (with the solution phase unchanged, a change ΔG per mole of atoms in the Gibbs energy of Al₃Zr multiplies the solubility by exp(4ΔG/RT)), cross-checked against direct minimization where the two agree.

This is ESPEI's parameter-generation step only. A real assessment adds its Markov-chain step against measured phase boundaries, and refits the solution phases together with the compounds. The strategy note's reason for ruling ESPEI out also deserves correcting: ESPEI is a fitting tool, not a source of assessed data, so the absence of existing ESPEI datasets for a system says nothing about whether it can be used there.

### 5. The open database through pycalphad

The repo's CALPHAD strategy plans its first screening stage on MatCalc's open aluminium database, `mc_al_v2.035.tdb`, through pycalphad. I checked that route, because nothing in the repo had run it.

- **It does not load as shipped.** The file is Latin-1 encoded, and pycalphad's parser rejects three MatCalc-only commands (`REFERENCE_ELEMENT`, `ATTACH_CONTRIBUTION`, `ADD_COMPOSITION_SET`) and two parameter types (`HMVA`, `SE`). [`clean_matcalc_tdb.py`](scripts/clean_matcalc_tdb.py) removes those 11 statements and keeps all 1,986 Gibbs-energy, interaction and magnetic parameters across 185 phases and 12 elements (Al, Cr, Cu, Fe, Mg, Mn, Ni, Sc, Si, Ti, Zn, Zr).
- **Once loaded it is fast enough to screen with.** For Al-5Mn-0.8Cr-0.6Zr (wt.%) with 67 candidate phases, an equilibrium takes 0.30 s per temperature and a Scheil solidification 24 s, on a runner busy with other jobs ([`calphad_al_mn_cr_zr.py`](scripts/calphad_al_mn_cr_zr.py)). One of 33 temperatures (925 K, at the eutectic) returned no phases, so a screening loop has to check for empty results.
- **The Zr-containing ternaries are pure extrapolation.** The database holds no parameter that involves Al, Mn and Zr together, none for Al, Cr and Zr, and none for Sc with Zr. It has no Cr-Zr compound at all (no Cr₂Zr Laves phase); Cr-Zr appears only in the solution phases. Al-Cr-Mn has 13 ternary parameters. The Al₃Zr phase admits Cu, Fe and Sc on the Zr sublattice but no Mn or Cr.
- **It contains a metastable L1₂ Al₃Zr phase**, 0.8 kJ/mol of atoms (8 meV/atom) above D0₂₃ in enthalpy, against 23 meV/atom from DFT and calorimetry.

For that composition the database predicts fcc Al with Al₆Mn, Al₁₂Mn and 0.7 mol.% Al₃Zr below 800 K, a liquidus near 1088 K with Al₄Cr as the primary phase, and Scheil solidification ending at 926 K. These are binary-plus-Al-Cr-Mn extrapolations.

The database itself is not redistributed here. It is free to download from [MatCalc's open databases page](https://www.matcalc.at/index.php/databases/open-databases).

### 6. AtomisticSkills

I used AtomisticSkills the way it is meant to be used: as an agent reading its `SKILL.md` procedures and running its scripts and tool servers. Outputs are in [`results/atomisticskills/`](results/atomisticskills/).

- **CALPHAD skills work, within narrow limits.** `mat-calphad-phase-diagram` drew the Al-Zr diagram from two open databases (COST507, shipped with pycalphad, and the cleaned MatCalc file) in about 80 s each, and `mat-calphad-property-diagram` drew phase fractions for Al-0.2Zr in 22 s. Both are binary only, with no Scheil mode and no way to exclude a phase. The MatCalc file has a duplicate fcc phase (`FCCAL`), so the phase-fraction plot shows the matrix switching phase at 415 K, which is an artefact.
- **The cluster expansion chain runs end to end.** Following `ml-cluster-expansion`: its sampler enumerated 400 ordered fcc Al-Zr structures of up to 16 atoms; I kept the 101 with at most 37.5 at.% Zr and added L1₂, D0₂₂ and D0₂₃ by hand; its MACE tool relaxed all 104 at fixed cell (an hour on the shared CPU); its trainer fitted 21 cluster interactions with a cross-validation error of 10 meV/atom.
- **What that expansion can and cannot tell us.** On the fixed cubic lattice, L1₂ is the ground state at Al₃Zr, with D0₂₃ 25 and D0₂₂ 104 meV/atom above it. That is in line with the usual explanation that coherency with the matrix favours L1₂, but a calculation this constrained does not establish it. But the dilute end is poorly described. For the most dilute training structure (one Zr in 16 sites) the energy to dissolve a Zr atom from L1₂ is 0.46 eV in the fixed-cell data and 0.41 eV in the fitted expansion, against 0.56 eV from the relaxed 108-atom cell of section 3. The expansion also misses D0₂₃ by 30 meV/atom. A solvus from it would be about ten times too high at 700 K. The skill's instruction to fix the cell suits ionic conductors, its home ground, better than a metal with a 12% atomic-size mismatch.
- **The Monte Carlo step did not give a phase boundary.** `mat-grand-canonical-mc` on 216 sites, 3 temperatures and 41 chemical potentials took 35 minutes on the shared CPU. Over the chemical-potential window I chose, the composition stayed between 18 and 24 at.% Zr at every temperature, so the sweep never left the ordered phase. I did not have time to widen it.
- **Its elasticity skill agrees with atomate2 once the strains match.** With the same potential, `mat-elasticity` gives C₁₁ = 169 and C₁₂ = 75 GPa for L1₂ Al₃Zr, against atomate2's 168 and 74. With its default shear strains of 3% and 6% it gives C₄₄ = 87 GPa; with 0.5% and 1% it gives 73, which matches atomate2 (73) and DFT (72.5). Use small strains for metals.
- **Without a Materials Project key** the database, hull and phase-diagram skills (`mat-db-mp`, `mat-phase-diagram`, the query step of `mat-stability`) do not run.
- **Two details to know.** Its `mlip` environment installs a CUDA build of PyTorch even with no GPU (6.6 GB; it runs on CPU). Its MACE tool converts models to single precision, where atomate2 was run in double.
- **Its rules for the agent are worth copying.** They require a written research plan before any simulation, user approval before installs or cluster jobs, every reported number tied to its model, parameters and raw output, and no mixing of PBE and r2SCAN energies.

### 7. MatClaw

**MatClaw (Rice) installs and passes its offline tests here, but it cannot do anything for us without an API key and a cluster.**

- `uv sync --project code` builds a 658 MB environment in under a minute. `pytest` from `code/` runs the offline tier: 363 passed, 8 skipped, 17 deselected, in 5 minutes. The tests use a scripted stand-in for the LLM, so they show that the agent loop, kernels and tools work, not that the agent does good science.
- A run needs `CLAUDE_API_KEY` (the default provider is `anthropic/claude-opus-5` through LiteLLM; OpenAI, Gemini and DeepSeek are also configured). It also needs `GEMINI_API_KEY` to be set to something, because the web-search key is expanded at start-up even though web search is off by default (`code/core/agent.py`, `_resolve_web_search`).
- Without a cluster the agent can only run Python in local kernels. Its calculation path is `jobflow_remote.submit_flow`, which needs a jobflow-remote project, MongoDB and SSH access. The shipped worker definitions are for two specific supercomputers (Perlmutter and Anvil).
- Nothing in its prompts, notes or examples concerns alloys, CALPHAD, phase diagrams, phonons or cluster expansion. Its three worked examples are a doped Si supercell, a VASP relaxation and an ABACUS run.
- It pins atomate2 0.0.23 and jobflow-remote 0.1.8. Current atomate2 is 0.1.7, so the flows used in this note are newer than what MatClaw would import.
- It has no approval or dry-run step. The agent's code runs with full file and network access unless it is inside the project's Docker container, which drops capabilities and caps resources but leaves the network open and mounts `~/.ssh` read-only.

The other MatClaw (DingyangLyu) is a separate, container-based agent built on a NanoClaw fork. Its README lists skill groups for cluster expansion and SQS, phase diagrams, phonons and elastic constants, and none for CALPHAD. Those skills are not in the repository at the commit I read (it holds 20 skill files, all for setting up the agent itself), so that list is the README's claim.

What MatClaw would add over a session like this one is small. This agent already has a shell, and AtomisticSkills supplies curated procedures. MatClaw's own argument is speed: a persistent kernel instead of a new Python process per step, which matters when loading potentials dominates.

### 8. DataBridge and forumai-sim

Neither is available to test. What is known comes from two abstracts in the MRS Fall 2026 program:

- **DataBridge** (EN09.03.01, Anubhav Jain, 1 December 2026): it "uses automatically generated agent skills to provide unified knowledge lookup across dozens of materials datasets", so an agent gets one retrieval interface instead of one integration per source.
- **forumai-sim** (MT03.06.03, Chen, Rahman, Lupo Pasini and Jain): a natural-language agent "built on the LangChain and atomate2 ecosystems" that runs VASP and over twenty potentials, on a laptop or a supercomputer, with commercial or locally served models.

The only public piece is [`forum-ai/mp-mcp`](https://github.com/forum-ai/mp-mcp), installable in Claude Code with `/plugin marketplace add forum-ai/mp-mcp` and `/plugin install mp-mcp@forum-ai-mp-mcp`. It needs a Materials Project API key.

For this lab DataBridge is the more interesting of the two, if it covers alloy data. [`alloy-databases.md`](../alloy-databases.md) surveys more than a dozen sources with different access models; a single lookup layer over them is what we lack. Whether DataBridge covers any of them is the first thing to ask.

### 9. A DFT check on the runner

The first two Edison reviews asked for DFT on the Al₃Zr gap. Those cells are small enough to run here. GPAW is an open-source plane-wave DFT code that installs from conda-forge in about a minute. [`dft_al3zr_gap.py`](scripts/dft_al3zr_gap.py) runs static PBE calculations (500 eV cutoff, 0.1 eV cold smearing, no relaxation) on the Materials Project geometries of the three Al₃Zr structures, fcc Al and hcp Zr. The PAW datasets are GPAW's defaults (`gpaw-data` 1.0.1): 3 valence electrons for Al and 12 for Zr, which includes the 4s and 4p semicore states. Each calculation is a jobflow job that launches GPAW under MPI, the way a workflow engine calls any DFT code. atomate2 itself has no GPAW workflow; jobflow is the engine underneath it.

| k-point density, per Å⁻¹ | L1₂ above D0₂₃, meV/atom | D0₂₂ above D0₂₃, meV/atom | Formation energy of D0₂₃, meV/atom | Run time for all five structures |
|---:|---:|---:|---:|---:|
| 6 | +26.8 | +26.1 | −487 | 13 minutes |
| 8 | +27.2 | +25.8 | −487 | 27 minutes |


- **It recovers the ordering, with a gap on the published scale.** L1₂ comes out 27 meV/atom above D0₂₃ on both grids (the two differ by 0.4), against 23 from Materials Project, Clouet et al. and calorimetry, and 41 in one other DFT study. No potential got above 14. The 4 meV/atom difference from Materials Project is not a volume effect: scanning three volumes per structure in GPAW ([`dft_volume_check.py`](scripts/dft_volume_check.py)) lowers both by about 1.5 meV/atom and moves the gap by 0.2. Raising the cutoff from 500 to 600 eV moves the gap by +0.0 meV/atom ([`dft_convergence_check.py`](scripts/dft_convergence_check.py), on the coarser grid); the matching test of the smearing width did not finish in the session.
- **It agrees with Materials Project's formation energy** of D0₂₃ Al₃Zr (−487 meV/atom from VASP) to within 1 meV/atom, with a different code and different PAW datasets. Agreement that close in a formation energy can owe something to cancelling errors in the elemental references; it does not by itself certify the polymorph gap.
- **A control on Al₃Sc agrees too.** The same setup gives L1₂ Al₃Sc a formation energy of −456 meV/atom (Materials Project −455, experiment −451) and puts its D0₂₂ form 89 meV/atom above L1₂ (Materials Project 93; MACE-MPA-0 78) ([`dft_gpaw_al3sc.json`](results/dft_gpaw_al3sc.json)).
- **So static DFT on these cells needs neither a licence nor a cluster.** The five calculations took 13 minutes on this runner's two cores with the coarser grid and 27 with the denser one. The 8-atom D0₂₃ cell took four-fifths of that.
- **What this does not do.** It is a cross-check, not a precision benchmark. The cutoff, the k-point grid and the volume were each changed once, and the smearing width not at all; that is a sensitivity check, not a convergence study. Only the volume was relaxed in GPAW (not the cell shape or the internal coordinates of D0₂₃), and the datasets were not compared with the ones Materials Project used. Either could move the gap by a few meV/atom. The phonons, which are the unresolved part, were not attempted. The usual finite-displacement route needs supercells of about a hundred atoms, which is impractical on two cores and routine on a cluster.

### Notes for anyone running atomate2 with potentials

These cost time in this session:

1. **Phonon supercell size.** atomate2's default (`min_length=20` Å) gives 500- to 800-atom supercells for these phases, too large for this CPU. At 12 Å (108 atoms) MatterSim showed false instabilities in L1₂ Al₃Zr near the zone centre; at 16 Å (256 to 400 atoms) they vanished.
2. **The quasi-harmonic flow rejects volumes on numerical noise.** It discards a volume if any phonon frequency is below −0.001 THz. The acoustic modes at the zone centre come out at −0.001 THz with a double-precision potential and −0.005 to −0.014 THz with a single-precision one, so every volume was rejected. Set `tol_imaginary_modes` (0.05 THz here) in the phonon maker's `generate_frequencies_eigenvectors_kwargs`.
3. **Its quantities are per formula unit, not per cell.** D0₂₃ Al₃Zr has 8 sites and 2 formula units, and I halved its entropy before noticing.
4. **`from_force_field_name` relaxes to 10⁻⁵ eV/Å.** For a 108-atom solute cell that relaxation took about 15 of the run's 19 minutes on the shared CPU.
5. **Each job loads its own copy of the potential**, 3 to 10 s each. For hundreds of small jobs in one process, cache the calculator (`cache_atomate2_calculators` in [`mlip_calculators.py`](scripts/mlip_calculators.py)).
6. **Potentials outside atomate2's list** load through `force_field_name={"@module": ..., "@callable": ...}`.

## What Edison's literature reviews add

Seven Edison Scientific tasks ran in this session: four literature reviews alongside the calculations, a referee-style review of the first draft of this note, a second review of the revision, and a third, narrow one of the DFT section. The answers, their references and the summary tables are in [`edison-trajectories/issue-307-atomistic-tools/`](../edison-trajectories/issue-307-atomistic-tools/). The points below are Edison's, with its citations in those files. I checked its sources only where this note says so.

**The review of the first draft** ([review](../edison-trajectories/issue-307-atomistic-tools/review_of_results.md), [its numerical audit](../edison-trajectories/issue-307-atomistic-tools/artifacts/review_of_results__numerical-audit-json.md)) reproduced the tables from the result files and then found four things wrong with what I had built on them. I confirmed each in the source papers and changed the note:

- **Cr₂Zr.** I had written that DFT fails for Cr₂Zr because experiment is 120 meV/atom more negative. That experiment was an indirect, high-temperature one. Direct calorimetry from 2024 agrees with PBE. The claim is gone, and so is my advice to leave everything involving Cr-Zr to Thermo-Calc.
- **The L1₂ gap with temperature.** I had recommended combining the DFT energy difference with MACE-MPA-0's phonons, while quoting a solvus correction (three times) that assumed no temperature dependence. The two were inconsistent, and published DFT phonons contradict the potential's. The note now gives both numbers and says which evidence supports which.
- **Clouet 2002.** I had said its 50-fold solubility underestimate was "DFT without phonons". It included a Debye-model estimate of the vibrations.
- **Missing references.** Calorimetry for Al₃Zr and for the L1₂ to D0₂₃ transformation, and measured elastic constants for D0₂₃, exist and are now in the tables.

It also pressed on points I have added to the limits: errors in the elemental entropies are as large as the formation entropy's apparent agreement, the dilute cell is not converged, and coherency and kinetics are out of scope. Its verdict on the first draft was that it should not be used to allocate effort without major revision.

**The second review, of the revision** ([review](../edison-trajectories/issue-307-atomistic-tools/review_of_revision.md), [point-by-point report](../edison-trajectories/issue-307-atomistic-tools/artifacts/review_of_revision__second-referee-report-md.md)) called it "substantially better" and said it would now support "a small, staged validation programme", not a broad campaign of calculations. Against the result files it confirmed the nine-potential table, both solvus scenarios, the second potential's elastic instabilities and the partitioning energies. It listed seven statements that were still overstated, which I have corrected: the two solvus scenarios are not error bounds, a difference between two functionals is not an error bar, one Al₃Sc elastic reference was incomplete, and several rounded factors were too generous. At its request the note now also states the reference structures, the dissolution reaction and the zero-point convention, and the recommendation says when the DFT work would change a decision.

What it still asks for, and this note does not provide: a complete audit trail (the reviewer saw summary files, not every script and raw output), a converged DFT-level validation of the free-energy differences that matter, and a comparison with a small set of measurements. Section 9, added after both reviews, supplies a first DFT check of the energy difference at 0 K; the phonons remain open.

**The third review, of section 9 only** ([review](../edison-trajectories/issue-307-atomistic-tools/review_of_dft_addition.md)) confirmed its numbers against the result files and accepted that static DFT on these cells needs no licence or cluster. It would not accept that the 0 K energies were "done", as I had written: the cutoff, the smearing and the PAW datasets were untested or undocumented, and the calculation shows the right ordering and scale, not a converged value. It also found a sentence that misattributed the run time, a path bug in the new driver, and four statements elsewhere that section 9 had made stale. All are corrected, and the datasets are now named. It withdrew its earlier objection to the Al₃Sc elastic references and confirmed the matched-subset statistics. The cutoff test was run after this review (section 9), and it has not seen it; the smearing test did not finish. The text as it stands now has not been reviewed again.

**First-principles data into CALPHAD** ([answer](../edison-trajectories/issue-307-atomistic-tools/dft_mlip_to_calphad.md), [priority table](../edison-trajectories/issue-307-atomistic-tools/artifacts/dft_mlip_to_calphad__prioritized-atomistic-calculation-portfolio.md)):

- The established inputs are 0 K formation enthalpies of compounds and sublattice end-members, mixing enthalpies of disordered solutions from special quasirandom structures, and phonon free energies, handed to ESPEI or DFTTK. Liquid thermodynamics is the expensive, uncertain end and is best left to assessed databases.
- Its ranking for a small group: (1) DFT formation enthalpies of the competing compounds, about 100 CPU-hours per small compound; (2) potentials for screening only; (3) mixing enthalpies; (4) phonons where entropy could reverse a close ordering; then interfaces, diffusion and liquids.
- It warns that universal potentials are "inadequate for unvalidated close polymorph ordering". The Al₃Zr result above is an instance.

**Has anyone built CALPHAD descriptions from universal potentials?** ([answer](../edison-trajectories/issue-307-atomistic-tools/precedent_mlip_calphad.md), [evidence table](../edison-trajectories/issue-307-atomistic-tools/artifacts/precedent_mlip_calphad__foundation-mlip-calphad-evidence.md)) Yes, since 2024, mostly with the ATAT-based PhaseForge and ESPEI, on binaries such as Pt-W, Cu-Zr, Ni-Re and Al-Zn. Edison's reading is that one-shot databases from potentials are poor (for Cu-Zr, 0.35 to 0.56 phase recall across eight potentials) and become useful only after refinement against measured phase equilibria. No aluminium-rich system with metastable precipitates is among them.

**Reference values** ([answer](../edison-trajectories/issue-307-atomistic-tools/reference_values_al_zr_mn_cr_sc.md), three tables in [`artifacts/`](../edison-trajectories/issue-307-atomistic-tools/artifacts/)): the DFT and experimental numbers used as references in this note. Edison flagged several of its own extractions as ambiguous between "per formula unit" and "per mole of atoms" (the Al-Zr calorimetry of Maciąg 2018), and could not retrieve the Wolverton and Ozoliņš 2006 table of solution enthalpies. The later review resolved the Maciąg values as per mole of atoms, which that paper's own comparison with earlier calorimetry confirms.

**Agentic tools** ([answer](../edison-trajectories/issue-307-atomistic-tools/agentic_atomistic_tools.md), [adoption table](../edison-trajectories/issue-307-atomistic-tools/artifacts/agentic_atomistic_tools__alloy-lab-agent-adoption-matrix.md)):

- Benchmarks put agents at 66 to 90% on well-specified single computational tasks, and most failures of multi-step workflows are scientific rather than operational: plausible, unconverged results. MatClaw's own paper shows this (a Curie temperature of 230 ± 35 K from under-equilibrated runs, 261 ± 10 K after a convergence checkpoint was added).
- The consistent recommendation is a workflow library with provenance (atomate2, AiiDA, pyiron) as the execution layer, with the agent on top for planning and error handling.
- The one published agent that drives CALPHAD for additive manufacturing wraps Thermo-Calc's TC-Python in tool servers and feeds a melt-pool model (Pak et al. 2026). No paper shows an agent driving pycalphad or ESPEI.
- Its conclusion for this lab: "the central bottleneck is not workflow orchestration but the thermodynamic models themselves".

The pickled PaperQA document stores of the four tasks (50 to 145 MB each) are not in the repository. They hold parsed publisher full text, and two exceed GitHub's file limit. [`artifacts/manifest.json`](../edison-trajectories/issue-307-atomistic-tools/artifacts/manifest.json) lists their storage IDs.

## Recommendation

**Use atomate2 as the lab's atomistic layer, with potentials for screening and DFT for the few energy differences that decide phase stability. Before computing anything more, find out what the commercial database already covers.** In order:

1. **Ask Thermo-Calc what TCAl10 contains for the four gaps found here.** How far it puts L1₂ Al₃Zr above D0₂₃, and whether it has assessed Al-Mn-Zr, Al-Cr-Zr and Cr-Zr descriptions. This costs an e-mail to a partner, and it decides whether steps 3 and 4 are needed at all. The open database has none of the three and an L1₂ gap a third of the measured one.
2. **Now, at no cost.** Keep the scripts here as the starting point. Add `MP_API_KEY` (free) to the repo secrets so the Materials Project tools work. Use the cleaned MatCalc database with pycalphad for first-pass screening, knowing it extrapolates every Zr-containing ternary.
3. **First DFT target: finish the 0 K check, then the phonons of L1₂ and D0₂₃ Al₃Zr.** Section 9 gives a first DFT cross-check of the gap with an open-source code on this runner. Completing it (a smearing test, relaxing the cell shape and internal coordinates in the same code, and comparing PAW datasets) is more of the same and needs no cluster. The phonons then test whether the gap changes with temperature, which separates the two solvus scenarios (1.4 and 3 times the database's metastable solubility). The usual route needs supercells of about a hundred atoms, so a cluster is the practical way to do it. The code can be open (GPAW ran here; atomate2 drives ABINIT and CP2K) or VASP with a licence. Other elements on the Zr site (Sc, Ti, Hf) would each need their own DFT data; a potential fine-tuned on Al₃Zr alone does not cover them.
4. **Second target: end-member energies for the missing ternaries.** Substitution energies of Mn and Cr in Al₃Zr and of Zr in Al₆Mn, Al₁₂Mn and Al₄₅Cr₇ are what a CALPHAD model of Al-Mn-Zr and Al-Cr-Zr needs for its sublattices. The potential calculation in section 3 is the template; these are 100-atom cells, so much larger DFT calculations than the cells of section 9. They constrain end-members, not ternary interactions or the liquid.
5. **Do not report a potential's result without a check.** MACE-MPA-0 came within a factor of 1.6 to 4.4 of the assessed solvus; MatterSim-5M, run identically, made hcp Zr unstable and differed by 0.3 eV and up to 5 k_B. Validate against DFT or a measurement for each new phase, run at least two potentials, and treat agreement with the training functional as the easy part. ORB-v3 came closest on the Al₃Zr gap and SevenNet-MF-ompa second; neither got the full benchmark here, and both deserve it.
6. **Leave to Thermo-Calc and to experiment** what equilibrium atomistics does not reach: liquids, Scheil solidification, and above all the kinetics that govern laser powder bed fusion (solute trapping, precipitation kinetics, diffusion, interface energies). A solvus alone does not say how much Zr stays in solution after the melt pool freezes.
7. **Agents:** load AtomisticSkills into Claude Code sessions for its procedures, and treat atomate2 as what executes. Skip MatClaw for now. Ask the FORUM-AI group about DataBridge access.

**Whether steps 3 and 4 are worth doing depends on what the lab will model.** Take an alloy with 0.18 at.% Zr in solution (the 0.6 wt.% of section 5) at 700 K. The driving force for L1₂ precipitation, kT ln(x/x_solvus) per Zr atom, is about 0.23 eV with the open database's L1₂, 0.17 eV with the 23 meV/atom gap, and 0.21 eV with the potential's phonons added. L1₂ precipitates in all three, so equilibrium screening is unaffected. A nucleation barrier scales as the inverse square of the driving force, so a precipitation-kinetics model (TC-PRISMA, kawin) would change substantially. If the lab plans such models for Al-Zr, the DFT phonons are worth their cost; if screening stays at equilibrium phase fractions, they are not. Either way, one measured ageing response (hardness or resistivity against time at two temperatures, for one Al-Zr alloy) would test the choice better than further calculation.

What that needs from the lab:

| Need | For |
|---|---|
| A question to Thermo-Calc about TCAl10's coverage | Step 1 |
| `MP_API_KEY` as a repo secret, passed in `claude.yml` | Materials Project tools in AtomisticSkills, `mp-mcp`, atomate2 examples |
| Cluster time for DFT phonons and 100-atom cells: a practical need, not a scientific one. The code can be open-source (GPAW, ABINIT, CP2K) or VASP with a licence; jobflow-remote with a MongoDB is one way to run atomate2 there | Steps 3 and 4 |
| A GPU runner or workstation (a convenience, not a requirement) | Melting points, liquids, large cells, fine-tuning a potential |
| `HF_TOKEN` with access to `facebook/UMA` | Testing the UMA and eSEN potentials, which are gated and which I could not run |
| A DataBridge key | Testing DataBridge |

## Limits of this exploration

- **The only DFT run here is the static check in section 9.** Every other DFT number is from Materials Project or from the literature.
- **Nothing here is validated against a measurement made for the purpose.** Agreement is with an open assessed database, with the potentials' training data, or with literature values. The assessed values are from MatCalc's open database, not TCAl.
- **The finite-temperature results I rely on are from one potential** (MACE-MPA-0), harmonic or quasi-harmonic. Its phonon difference between L1₂ and D0₂₃ disagrees with published DFT. The second potential run the same way (MatterSim-5M) is not a usable cross-check, for the reasons in section 2.
- **Left out of every free energy computed here with a potential:** anharmonicity beyond the quasi-harmonic volume dependence, electronic excitations, magnetism, non-ideal mixing in the matrix, disorder in the precipitate, and the coherency strain and interface energy of real nanometre precipitates. (The assessed CALPHAD functions do carry solution interactions and magnetic terms.) The first two grow toward melting; magnetism could change conclusions about Mn and Cr.
- **The dilute limit is converged for the energies only.** A 256-atom cell changes the Zr and Sc impurity enthalpies by 2 meV or less; the vibrational part was computed in the 108-atom cell alone.
- **Convergence tests are few.** Done: the phonon supercell size (108 against 256 atoms, after it failed visibly), the solute cell size for energies (108 against 256 atoms), and, for the DFT check, the k-point grid (two densities), the volume (three points per structure) and the cutoff (500 against 600 eV). Not done: the DFT smearing width, the phonon supercell beyond 256 to 400 atoms, and strain amplitudes, displacement size and relaxation tolerances, which are atomate2's defaults.
- **Cu-Cr-Zr got only the formation-energy benchmark**, and Al-Mn-Cr-Zr no finite-temperature work beyond the equilibrium and Scheil check with the open database.
- **This is equilibrium thermodynamics.** It says nothing about solute trapping, precipitation kinetics or anything else rate-controlled in laser powder bed fusion.
- **The MatClaw assessment rests on its tests and source**, not on a live run. DataBridge and forumai-sim were not tested at all.

## Reproducing this

```bash
cd atomistic-workflow-tools/scripts
./install_envs.sh                       # environments under /tmp/explore/envs (set EXPLORE_ROOT to move them)
A=/tmp/explore/envs/a2-mace/bin/python  # MACE;  the others: /tmp/explore/envs/a2-generic/bin/python
C=/tmp/explore/envs/calphad/bin/python
R=../results

$A fetch_mp_optimade.py Al Zr Mn Cr Sc Cu --max-elements 3 -o $R/mp_reference.json
$A a2_relax_benchmark.py MACE-MPA-0 --ref $R/mp_reference.json --out $R/relax/relax_MACE-MPA-0.jsonl
$A analyze_formation_energies.py --ref $R/mp_reference.json --relax-dir $R/relax -o $R
$A polymorph_gap.py $R/relax $R/relax_small_al_zr -o $R/al3zr_polymorph_gap.json
$A a2_phase_properties.py MACE-MPA-0 --ref $R/mp_reference.json --out-dir $R/props \
     --min-length 16 --phases Al:mp-134 Al3Zr_L12:mp-569775 Al3Zr_D023:mp-395 Zr:mp-131
$A analyze_phase_properties.py --props-dir $R/props -o $R/phase_properties.json
$A a2_dilute_solutes.py MACE-MPA-0 --ref $R/mp_reference.json $R/mp_elements_extra.json \
     --solutes Zr Sc Mn Cr --out $R/solutes/solutes_MACE-MPA-0.json
$A a2_solvus_first_principles.py MACE-MPA-0 --ref $R/mp_reference.json \
     --cases Zr:Al3Zr_D023:mp-395 Sc:Al3Sc_L12:mp-2121 --out $R/solvus/solvus_MACE-MPA-0.json
$A a2_partitioning.py MACE-MPA-0 --ref $R/mp_reference.json \
     --solutes-json $R/solutes/solutes_MACE-MPA-0.json --solutes Mn Cr Sc --out $R/partitioning/partitioning_MACE-MPA-0.json

# CALPHAD side: download mc_al_v2.035.tdb from MatCalc's open databases page first
$C clean_matcalc_tdb.py mc_al_v2.035.tdb mc_al_clean.tdb
$C calphad_reference.py mc_al_clean.tdb -o $R/calphad_reference.json
$C calphad_al_mn_cr_zr.py mc_al_clean.tdb -o $R/calphad_al_mn_cr_zr.json
$C calphad_with_computed_compounds.py mc_al_clean.tdb --per-entry $R/formation_energy_per_entry.json \
     --finite-t $R/phase_properties.json --workdir espei_runs -o $R/calphad_with_computed_compounds.json

# DFT check with GPAW (the driver needs jobflow; GPAW runs from its own environment)
$A dft_al3zr_gap.py --ref $R/mp_reference.json --gpaw-env /tmp/explore/envs/gpaw \
     --ecut 500 500 --kdens 6 8 --workdir dft -o $R/dft_gpaw_al3zr.json
$A dft_al3zr_gap.py --ref $R/mp_reference.json --gpaw-env /tmp/explore/envs/gpaw --ecut 500 --kdens 8 --workdir dft \
     --extra Al3Sc_L12:mp-2121 Al3Sc_D022:mp-999204 Sc_hcp:mp-67 -o $R/dft_gpaw_al3sc.json
$A dft_volume_check.py --ref $R/mp_reference.json --gpaw-env /tmp/explore/envs/gpaw --workdir dft --kdens 6 \
     -o $R/dft_gpaw_volume_check.json
$A dft_convergence_check.py --ref $R/mp_reference.json --gpaw-env /tmp/explore/envs/gpaw --workdir dft --kdens 6 \
     --test-ecut 600 --test-width 0.05 -o $R/dft_gpaw_convergence_check.json

$A analyze_solutes.py --solutes-dir $R/solutes --per-entry $R/formation_energy_per_entry.json \
     --calphad $R/calphad_reference.json --solvus-dir $R/solvus -o $R/solutes_summary.json
$A make_tables.py --results $R          # the tables in this file
$A make_figures.py --results $R --out ../figures
```

Wrap any potential run in `./capped.sh 6G ...` to put it under a memory cap. The relaxation, solute, solvus and property scripts save as they go, so an interrupted run resumes.

| Files | What they hold |
|---|---|
| [`results/mp_reference.json`](results/mp_reference.json), [`mp_elements_extra.json`](results/mp_elements_extra.json) | Materials Project structures and DFT stability data (CC BY 4.0) |
| [`results/relax/`](results/relax/), [`relax_small_al_zr/`](results/relax_small_al_zr/), [`al3zr_polymorph_gap.json`](results/al3zr_polymorph_gap.json) | One line per relaxed structure and potential, with the final structure; the Al₃Zr polymorph gap for nine potentials |
| [`results/formation_energy_summary.json`](results/formation_energy_summary.json), [`formation_energy_per_entry.json`](results/formation_energy_per_entry.json) | Errors against DFT and hull analysis |
| [`results/props/`](results/props/), [`phase_properties.json`](results/phase_properties.json) | Quasi-harmonic and elastic results |
| [`results/solutes/`](results/solutes/), [`solutes_256_atoms/`](results/solutes_256_atoms/), [`solvus/`](results/solvus/), [`partitioning/`](results/partitioning/), [`solutes_summary.json`](results/solutes_summary.json) | Dilute solutes, the first-principles solvus, partitioning |
| [`results/calphad_reference.json`](results/calphad_reference.json), [`calphad_al_mn_cr_zr.json`](results/calphad_al_mn_cr_zr.json), [`calphad_with_computed_compounds.json`](results/calphad_with_computed_compounds.json) | CALPHAD values from the MatCalc open database |
| [`results/dft_gpaw/`](results/dft_gpaw/), [`dft_gpaw_al3zr.json`](results/dft_gpaw_al3zr.json), [`dft_gpaw_al3sc.json`](results/dft_gpaw_al3sc.json), [`dft_gpaw_volume_check.json`](results/dft_gpaw_volume_check.json), [`dft_gpaw_convergence_check.json`](results/dft_gpaw_convergence_check.json) | The GPAW DFT check of the Al₃Zr polymorphs, the Al₃Sc control, the volume scan and the cutoff and smearing checks |
| [`results/atomisticskills/`](results/atomisticskills/) | Outputs of the AtomisticSkills runs |
| [`results/speed/`](results/speed/) | Potential timings on the runner |
