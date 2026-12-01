# atomate2, DataBridge, MatClaw and AtomisticSkills for the alloy workflows

This note answers [issue 307](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/307): what these four tools are, which of them run today, and whether they help with the thermodynamics and phase stability of the proposal's alloy families (Al-Zr and Al-Mn-Cr-Zr, with Al-Sc as the reference). Everything was installed and run in one six-hour GitHub Actions session on 1 December 2026, with four Edison Scientific literature reviews alongside.

"Potential" below means a universal machine-learned interatomic potential (MACE, MatterSim, SevenNet, CHGNet): a model trained on DFT data that returns energies and forces for any composition, thousands of times faster than DFT.

## Summary

1. **atomate2 is the one to adopt.** It ran every calculation here from one Python API with no database server: relaxations, elastic constants, phonons and quasi-harmonic free energies. The same workflows drive VASP on a cluster, which is the part the lab cannot do yet.
2. **Potentials run through atomate2 answer some of our thermodynamic questions well, on a free CI runner.** With MACE-MPA-0:
   - formation energies are within 9 meV/atom of DFT on average over 120 compounds;
   - the entropy of formation of Al₃Zr comes out at −9.3 J/mol/K, against −8.8 in the assessed CALPHAD database;
   - the solvus of Zr and Sc in aluminium, from energies and phonons, lands within a factor of 2 to 4 of the assessed one.
3. **They get the central Al-Zr question wrong.** DFT puts the metastable L1₂ form of Al₃Zr 23 meV/atom above the stable D0₂₃ form. The four potentials give +5, −2, −11 and −43 meV/atom, so three of them predict the wrong equilibrium phase. That difference needs DFT. It is a small calculation (4 and 8 atoms).
4. **The result that changes a prediction:** the open CALPHAD database puts L1₂ only 8 meV/atom above D0₂₃. Using the DFT value instead triples the metastable Zr solubility at 700 K (0.012 against 0.004 at.%), which is the quantity that sets the driving force for L1₂ precipitation.
5. **Computed data refines an assessed database; it does not replace one.** Swapping 0 K compound energies into the open database lowers the predicted Zr solubility by a factor of 300 or more. Adding the phonon entropy brings it back within a factor of 2 to 3.
6. **For Mn and Cr, first-principles data will not settle the thermodynamics.** Two standard DFT functionals disagree by 64 meV/atom on the Mn- and Cr-containing compounds, and on the sign for Cr₂Zr, where experiment is more negative than both.
7. **The agent tools are a mixed bag for us.** AtomisticSkills is usable now, as a library of procedures for an agent like this one. MatClaw needs an API key and a cluster and contains nothing about alloys. DataBridge and forumai-sim are not public.

What I recommend, and what it needs from the lab, is in [the last section](#recommendation).

## The tools

| Tool | What it is | Licence, version read | Ran here? | What it needs that we lack |
|---|---|---|---|---|
| [atomate2](https://github.com/materialsproject/atomate2) | A library of about 240 workflow builders on [jobflow](https://github.com/materialsproject/jobflow): VASP, CP2K, FHI-aims, ABINIT, Q-Chem, JDFTx, LAMMPS, OpenMM, and potentials. It powers the Materials Project. | BSD-3-Clause-LBNL, 0.1.7 | Yes. Every potential-based workflow below ran with `run_locally`, no database server. | For DFT: a VASP licence, pseudopotentials and a cluster. |
| DataBridge | The data layer of FORUM-AI, the system in Anubhav Jain's MRS talk (EN09.03.01): automatically generated agent skills that give one lookup interface across dozens of materials datasets. | No public code. A hosted service (version 0.5.0) answers at `databridge.forum-ai.org` and refuses requests without a key. | No. | A key from the FORUM-AI group. |
| forumai-sim | The simulation half of the same talk (MT03.06.03): a LangChain agent on atomate2 that runs VASP and over twenty potentials. | No public code found. | No. | Availability. |
| [mp-mcp](https://github.com/forum-ai/mp-mcp) | The one public FORUM-AI piece: a Materials Project server and skill for Claude Code and other agents. | LBNL BSD-style, 0.4.0 | Not run. | `MP_API_KEY`. |
| [MatClaw](https://github.com/cz2014/MatClaw) (Rice) | An agent that writes and runs Python in persistent kernels against pymatgen, ASE and atomate2, and submits cluster jobs through jobflow-remote ([arXiv:2604.02688](https://arxiv.org/abs/2604.02688)). | MIT per its README, 0.1.0, last commit 2026-08-25 | Installed. Its offline tests pass: 363 passed, 8 skipped. No live run. | An LLM API key. For real calculations: a cluster, SSH key, MongoDB and VASP. |
| [MatClaw](https://github.com/DingyangLyu/MatClaw) (unrelated project, same name) | A container-based agent whose README lists 240 skills, with Quantum ESPRESSO and LAMMPS in the image. | Apache-2.0, last commit 2026-10-25 | Read only. | An LLM API key and a container runtime. |
| [AtomisticSkills](https://github.com/learningmatter-mit/AtomisticSkills) (MIT Learning Matter) | 133 skills and 10 tool servers that a coding agent such as Claude Code loads: potentials, DFT input and parsing, cluster expansion, CALPHAD plots, phonons, melting points ([arXiv:2605.24002](https://arxiv.org/abs/2605.24002)). | MIT, 2.0.0, last commit 2026-11-24 | Yes. I used its skills directly, as the agent. | `MP_API_KEY` for its database, stability and phase-diagram skills; `HF_TOKEN` for the UMA potential; a GPU for molecular dynamics. |

DataBridge was identified from the MRS Fall 2026 program, not from the talk itself. I did not try to get past the key on the hosted service.

## What ran on the runner

Everything below ran on a standard GitHub-hosted runner: 4 virtual cores (2 physical), 15 GB RAM, no GPU, six-hour limit.

**Installs took under ten minutes.** [`install_envs.sh`](scripts/install_envs.sh) builds five environments with `uv` and CPU-only PyTorch: atomate2 with MACE; atomate2 with CHGNet, SevenNet, MatterSim and ORB; pycalphad with ESPEI and scheil; AtomisticSkills (its own `cpu` and `mlip` environments, 9 GB together); and MatClaw. The potentials need two environments because their `e3nn` pins conflict, which is also why atomate2 splits its optional dependencies into separate groups.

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

**Nothing ran out of memory.** Each compute process ran under a cgroup memory cap of 6 to 7 GB ([`capped.sh`](scripts/capped.sh)), with 8 GB of extra swap as a cushion. The binding limit was the two physical cores, not RAM.

**Reference data without an API key.** Materials Project's OPTIMADE endpoint returns structures and, in a `_mp_stability` field, the PBE and r2SCAN formation energies and hull distances. [`fetch_mp_optimade.py`](scripts/fetch_mp_optimade.py) pulled all 171 entries with up to three of Al, Zr, Mn, Cr, Sc and Cu ([`mp_reference.json`](results/mp_reference.json), CC BY 4.0). The 162 with at most 60 atoms are the benchmark set.

### 1. Formation energies and phase stability against DFT

Each of the 162 structures was relaxed (cell and positions) with atomate2's `ForceFieldRelaxMaker` ([`a2_relax_benchmark.py`](scripts/a2_relax_benchmark.py)). Formation energies use each potential's own energies for the elemental ground states, and are compared with Materials Project PBE values ([`analyze_formation_energies.py`](scripts/analyze_formation_energies.py)). Errors are in meV/atom.

| Potential | Compounds | Mean abs. error | Without Mn or Cr | With Mn or Cr | Largest error | PBE-stable phases also stable in the potential | Other phases it calls stable |
|---|---:|---:|---:|---:|---:|---:|---:|
| MACE-MPA-0 | 120 | 9 | 9 | 10 | 89 | 44 of 46 | 6 |
| MatterSim-5M | 120 | 23 | 22 | 24 | 327 | 36 of 46 | 14 |
| SevenNet-0 | 120 | 30 | 19 | 44 | 161 | 37 of 46 | 22 |
| CHGNet | 120 | 55 | 49 | 62 | 179 | 28 of 46 | 28 |
| r2SCAN against PBE (DFT against DFT) | 69 | 39 | 29 | 64 | 201 | | |

The last row is the disagreement between two DFT functionals on the entries Materials Project has computed with both. **For these alloys, MACE-MPA-0 reproduces PBE about four times more closely than a second DFT functional does.** The choice of functional, not the potential, is the larger uncertainty.

![Two bar charts. Left: mean absolute formation-energy error against PBE is 9 meV/atom for MACE-MPA-0, 23 for MatterSim-5M, 30 for SevenNet-0 and 55 for CHGNet, against 39 between the r2SCAN and PBE functionals. Right: the energy of L1₂ Al₃Zr above D0₂₃ is +23 meV/atom in two DFT studies and +41 in a third, +8 in the open CALPHAD database, and +5, −2, −11 and −43 for the four potentials.](figures/formation_energy_and_al3zr_ordering.png)

**The Al₃Zr polymorphs are where the potentials fail.** L1₂ is the coherent, metastable precipitate that strengthens Al-Zr alloys; D0₂₃ is the equilibrium phase. Energies above D0₂₃, in meV/atom:

| Source | L1₂ | D0₂₂ |
|---|---:|---:|
| DFT, PBE (Materials Project) | +22.9 | +24.9 |
| DFT, r2SCAN (Materials Project) | +21.2 | +33.3 |
| DFT, LDA (Clouet 2002) and PBE (Huang 2019), from the Edison review | +23 and +41 | |
| MACE-MPA-0 | +5.3 | +10.3 |
| MatterSim-5M | −1.9 | +16.9 |
| CHGNet | −10.5 | +10.5 |
| SevenNet-0 | −42.8 | +37.4 |

A mean error of 9 meV/atom is the same size as the gap being asked about, so the ranking of close polymorphs cannot be read off a potential.

**Key compounds**, formation energy in meV/atom. The CALPHAD column is the formation enthalpy at 298 K in the MatCalc open database (section 5). Experimental values are the ones the Edison review reported without a normalization caveat.

| Compound | CALPHAD | Experiment | DFT PBE | DFT r2SCAN | MACE-MPA-0 | MatterSim-5M | SevenNet-0 | CHGNet |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Al₃Zr, D0₂₃ | −449 | | −487 | −531 | −476 | −499 | −492 | −539 |
| Al₃Zr, L1₂ | −440 | | −464 | −510 | −471 | −501 | −535 | −550 |
| Al₂Zr | −478 | | −538 | −615 | −535 | −552 | −550 | −585 |
| Al₃Sc, L1₂ | −435 | −451 | −455 | −479 | −449 | −467 | −460 | −468 |
| Al₁₂Mn | −100 | | −99 | −77 | −96 | −65 | −102 | −128 |
| Al₆Mn | −184 | | −174 | −137 | −176 | −149 | −195 | −240 |
| Al₁₁Mn₄ | −245 | | −277 | −266 | −256 | −262 | −293 | −304 |
| Al₄₅Cr₇ (Al₇Cr) | −131 | | −117 | −93 | −105 | −103 | −150 | −175 |
| Mn₂Zr, C15 | −191 | | −187 | n/a | −184 | −195 | −210 | −203 |
| Cr₂Zr, C15 | not in the database | −153 ± 20 | −32 | +169 | −40 | −58 | −115 | −90 |

Three things to read from it:

- **Cr₂Zr is not described by either functional.** PBE is 120 meV/atom less negative than the one calorimetric value, and r2SCAN has the wrong sign. The two most accurate potentials reproduce PBE's answer; the other two land nearer experiment, but they are also the two that are furthest from PBE elsewhere. The magnetic reference state of Cr is the usual explanation. Any first-principles work on Cr-Zr or Cu-Cr-Zr starts from this problem.
- **Al-rich Al-Mn and Al-Cr compounds agree between PBE and the assessed database within about 30 meV/atom.** r2SCAN is further from the assessed values for three of the four.
- **No ternary compound is known in the Al-rich corner.** Materials Project holds three Al-Mn-Zr and four Al-Cr-Zr entries, none with more than 50 at.% Al. One (Zr₃Mn₈Al) is on the PBE hull. The Al-Cr-Zr ones are at least 65 meV/atom above it in PBE and at least 53 in MACE-MPA-0. So there is no Al-rich ternary phase to test, and whether one exists is an open question a structure search could address.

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

Aluminium is within 10% of experiment on every column. The entropies of the elements are too high (Al by 10%; Zr by about 17% against the handbook value of 39.0), the known tendency of these potentials to make lattices slightly too soft.

**Formation quantities of the compounds**, from the same runs:

| Compound | ΔH_f at 300 K, kJ/mol of atoms | ΔS_f at 300 K, J/mol/K | Same two numbers in the assessed database |
|---|---:|---:|---:|
| Al₃Zr, D0₂₃ | −45.5 | −9.3 | −43.3 and −8.8 |
| Al₃Zr, L1₂ | −45.0 | −7.9 | −42.5 and −8.5 |
| Al₃Zr, D0₂₂ | −44.6 | −9.3 | not in the database |
| Al₃Sc, L1₂ | −43.0 | −6.2 | −42.0 (enthalpy) |

The large negative entropy of formation in the assessed database is physical: the compounds are much stiffer than the elements. The computed value is probably somewhat too negative, because the potential's elemental entropies are too high. For Al₃Sc, −6.2 J/mol/K is 3.0 k_B per Sc atom; the DFT value the Edison review found is 2.66 k_B (Mao 2011).

**L1₂ against D0₂₃ with temperature.** G(L1₂) − G(D0₂₃) in meV/atom:

| Source | 0 K | 300 K | 600 K | 900 K |
|---|---:|---:|---:|---:|
| Assessed CALPHAD (MatCalc open database) | | +7.3 | +6.4 | +5.5 |
| MACE-MPA-0 alone | +3.7 | +0.5 | −4.4 | −10.0 |
| DFT (PBE) energy at 0 K plus MACE-MPA-0 phonons | +21.3 | +18.1 | +13.2 | +7.6 |

![Line chart of the Gibbs energy of L1₂ Al₃Zr minus D0₂₃ against temperature. The assessed database falls from 7 to 5 meV/atom between 300 and 1000 K. MACE-MPA-0 alone starts at 4 and crosses zero near 330 K. The DFT energy at 0 K combined with MACE-MPA-0 phonons starts at 21 and stays positive, reaching 7 at 950 K.](figures/al3zr_l12_minus_d023.png)

With the potential alone, L1₂ becomes the stable phase above about 330 K, which contradicts experiment. The error is in the 0 K energy, not the phonons. Phonons lower L1₂ by 14 meV/atom between 0 and 900 K; added to the DFT energy difference, L1₂ stays metastable throughout and the gap closes toward the assessed value at high temperature. **A DFT energy for the difference plus potential phonons for its temperature dependence is the combination I would use.** The phonon part is what costs hundreds of CPU-hours in DFT and minutes here.

**Elastic constants** in GPa, MACE-MPA-0 against the references the Edison review collected:

| Phase | C₁₁ | C₁₂ | C₄₄ | Reference C₁₁, C₁₂, C₄₄ |
|---|---:|---:|---:|---|
| fcc Al | 115 | 65 | 29 | 107, 61, 28 (experiment, 300 K) |
| Al₃Zr, L1₂ | 168 | 74 | 73 | 176, 66, 73 (DFT, PBE) |
| Al₃Sc, L1₂ | 158 | 60 | 75 | 189, 43, 66 (experiment); 185, 42, 73 (DFT, PBE) |
| Al₃Zr, D0₂₃ | 204 | 82 | 84 | none found. Also C₁₃ = 63, C₃₃ = 206, C₆₆ = 116 |
| Al₃Zr, D0₂₂ | 218 | 102 | 83 | none sought. Also C₁₃ = 38, C₃₃ = 193, C₆₆ = 151 |

Al and L1₂ Al₃Zr are within 12% of the references. Al₃Sc is not: C₁₁ is 15% low and C₁₂ 40% high. MatterSim-5M gives C₁₁ = 100 and C₁₂ = 86 GPa for L1₂ Al₃Zr, an almost unstable lattice, and its softest zone-boundary phonon in that phase is 0.3 to 0.4 THz where MACE-MPA-0 has 3.8 THz. Elastic and vibrational properties differ far more between potentials than energies do.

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

**The solvus from first principles.** How much solute dissolves is set by the reaction that moves one solute atom from its precipitate into solution. [`a2_solvus_first_principles.py`](scripts/a2_solvus_first_principles.py) runs atomate2's `PhononMaker` on the three phases involved (the 108-atom solute cell, pure Al and the compound) and evaluates x = exp(−(ΔE + ΔF_vib)/kT).

| Potential | Reaction | ΔE, eV | ΔS_vib at 900 K, k_B | x at 900 K, energies only, at.% | With phonons, at.% | Assessed CALPHAD, at.% |
|---|---|---:|---:|---:|---:|---:|
| MACE-MPA-0 | Zr from D0₂₃ Al₃Zr | 0.58 | +0.60 | 0.054 | 0.095 | 0.032 |
| MACE-MPA-0 | Zr from L1₂ Al₃Zr | 0.56 | −0.01 | 0.071 | 0.067 | 0.042 |
| MACE-MPA-0 | Sc from L1₂ Al₃Sc | 0.71 | +1.37 | 0.011 | 0.041 | 0.14 |
| MatterSim-5M | Zr from D0₂₃ Al₃Zr | 0.93 | +5.51 | 0.0006 | 0.16 | 0.032 |
| MatterSim-5M | Zr from L1₂ Al₃Zr | 0.94 | +3.62 | 0.0006 | 0.021 | 0.042 |
| MatterSim-5M | Sc from L1₂ Al₃Sc | 1.04 | +3.66 | 0.0002 | 0.006 | 0.14 |

![Three line charts of solute dissolved in fcc Al against temperature from 600 to 930 K on a logarithmic axis. For Zr against D0₂₃ Al₃Zr and against L1₂ Al₃Zr, MACE-MPA-0 lies two to four times above the assessed CALPHAD curve. For Sc against L1₂ Al₃Sc it lies three to four times below with phonons and thirteen times below with energies only.](figures/solvus_zr_sc.png)

- **MACE-MPA-0 is within a factor of 2 to 4 of the assessed solvus for both solutes**, and its numbers match what is known. For Sc, the experimental solvus gives 0.61 to 0.72 eV and 1.4 k_B (Fujikawa and Hatch, as cited in the Edison review); MACE-MPA-0 gives 0.71 eV and 1.37 k_B. For Zr the measured maximum solubility is 0.083 at.% at 934 K; this calculation gives 0.12 at.% there.
- **Phonons matter.** They raise the Sc solubility four times. The Edison review notes that DFT without them underestimated the Zr solubility 50 times (Clouet 2002).
- **The second potential does not confirm the first.** MatterSim-5M's dissolution energies are 0.3 eV higher and its vibrational entropies 2 to 5 k_B higher. The two errors partly cancel, but neither number is credible, and the cause is the soft lattice noted above. One potential agreeing with experiment is not validation of the method.
- The same energies for Mn from Al₆Mn (0.77 eV) and Cr from Al₄₅Cr₇ (0.63 eV) compare with solvus slopes of 0.71 and 0.54 eV in the assessed database.

**Do Mn and Cr dissolve in the Al₃Zr precipitate?** The open database assumes not. [`a2_partitioning.py`](scripts/a2_partitioning.py) moves one solute atom from the Al matrix onto a site of a 108-atom L1₂ Al₃Zr cell (MACE-MPA-0, eV; positive means it stays in the matrix):

| Solute | Onto a Zr site | Onto an Al site |
|---|---:|---:|
| Mn | +1.22 | +0.41 |
| Cr | +0.81 | +0.67 |
| Sc (control) | −0.25 | +1.53 |

Sc goes onto the Zr sublattice, as in the known Al₃(Sc,Zr) precipitates. Mn and Cr are rejected by at least 0.4 eV, a partition ratio of about 10⁻³ at 700 K, so the database's assumption looks sound. The caveat is section 1's: Mn and Cr energetics carry the largest DFT uncertainty.

### 4. Computed energies into CALPHAD

[`thermocalc_3b_calphad_strategy_full.md`](../edison-trajectories/thermocalc_3b_calphad_strategy_full.md) ruled ESPEI out because no assessed datasets exist for Al-Zr, Al-Mn, Mn-Zr or Cr-Zr. This tests whether computed data fills that gap, on the Al-Zr compounds.

[`espei_alzr.py`](scripts/espei_alzr.py) writes ESPEI datasets from a table of formation energies (and, where quasi-harmonic results exist, enthalpies and entropies against temperature) and runs ESPEI's parameter generation, which returns G = a + bT for each of the eleven Al-Zr compounds. [`calphad_with_computed_compounds.py`](scripts/calphad_with_computed_compounds.py) swaps those into the open MatCalc database, leaving the liquid and the solid solutions as assessed, and recomputes the Zr solvus.

| Compound energies from | Al₃Zr a, kJ/mol | b, J/mol/K | Zr in Al at 900 K against D0₂₃, at.% | Against L1₂, at.% | Ratio L1₂ to D0₂₃ at 700 K | Liquid first appears at the Al₃Zr composition, K |
|---|---:|---:|---:|---:|---:|---:|
| The database as assessed | −43.3 | +8.8 | 0.032 | 0.042 | 1.5 | 1820 |
| DFT (PBE), 0 K only | −47.0 | 0 | 0.00006 | 0.0002 | 4.6 | above 2300 |
| MACE-MPA-0, 0 K only | −46.0 | 0 | 0.0001 | 0.0001 | 1.4 | above 2300 |
| MACE-MPA-0 with quasi-harmonic entropy for Al₃Zr | −45.8 | +9.9 | 0.014 | 0.009 | 0.7 | 1500 |
| Assessed D0₂₃, with L1₂ placed above it by the DFT (PBE) difference | −43.3 | +8.8 | 0.032 | 0.10 | 4.6 | 1820 |
| Assessed D0₂₃, with L1₂ placed by MACE-MPA-0 (0 K) | −43.3 | +8.8 | 0.032 | 0.041 | 1.4 | 1820 |

- **The plumbing works.** Computed numbers go through ESPEI into a database that pycalphad reads, in a few seconds.
- **0 K energies alone are unusable.** Without the entropy term the compound is too stable at temperature: solubility at 900 K drops by a factor of 500 with the DFT energies and 300 to 7,000 with the four potentials', and Al₃Zr no longer melts below 2300 K.
- **With the phonon entropy the computed description is in the right range.** Solubility is within a factor of 2.2 of the assessed value at 900 K and 3.2 at 700 K. Melting is 320 K too low, which reflects mixing a computed compound with a liquid that was fitted to a different one.
- **The use I would defend is the fifth row.** Keep every assessed parameter and use first-principles data for a difference the database describes poorly. With the DFT gap, the metastable L1₂ solvus sits 4.6 times above the stable one at 700 K instead of 1.5 times. The first-principles study the Edison review cites (Clouet 2002) found 3.3 at 934 K, where this construction gives 3.1.

One numerical warning: pycalphad's equilibrium solver is not reliable for solubilities below about 10⁻⁸ mole fraction, where its points stop following exp(−ΔH/kT). The table uses the exact dilute-limit relation instead (a change ΔG in the compound's Gibbs energy multiplies solubility by exp(4ΔG/RT)), cross-checked against direct minimization where that is reliable.

This is ESPEI's parameter-generation step only. A real assessment adds its Markov-chain step against measured phase boundaries, and refits the solution phases together with the compounds.

### 5. The open database through pycalphad

The repo's CALPHAD strategy plans its first screening stage on MatCalc's open aluminium database, `mc_al_v2.035.tdb`, through pycalphad. I checked that route, because nothing in the repo had run it.

- **It does not load as shipped.** The file is Latin-1 encoded, and pycalphad's parser rejects three MatCalc-only commands (`REFERENCE_ELEMENT`, `ATTACH_CONTRIBUTION`, `ADD_COMPOSITION_SET`) and two parameter types (`HMVA`, `SE`). [`clean_matcalc_tdb.py`](scripts/clean_matcalc_tdb.py) removes those 11 statements and keeps all 1,986 Gibbs-energy, interaction and magnetic parameters across 185 phases and 12 elements (Al, Cr, Cu, Fe, Mg, Mn, Ni, Sc, Si, Ti, Zn, Zr).
- **Once loaded it is fast enough to screen with.** For Al-5Mn-0.8Cr-0.6Zr (wt.%) with 67 candidate phases, an equilibrium takes 0.30 s per temperature and a Scheil solidification 24 s, on a runner busy with other jobs ([`calphad_al_mn_cr_zr.py`](scripts/calphad_al_mn_cr_zr.py)). One of 33 temperatures (925 K, at the eutectic) returned no phases, so a screening loop has to check for empty results.
- **The Zr-containing ternaries are pure extrapolation.** The database holds no parameter that involves Al, Mn and Zr together, none for Al, Cr and Zr, and none for Sc with Zr. It has no Cr-Zr compound at all (no Cr₂Zr Laves phase); Cr-Zr appears only in the solution phases. Al-Cr-Mn has 13 ternary parameters. The Al₃Zr phase admits Cu, Fe and Sc on the Zr sublattice but no Mn or Cr.
- **It contains a metastable L1₂ Al₃Zr phase**, 0.8 kJ/mol of atoms (8 meV/atom) above D0₂₃ in enthalpy, against 23 meV/atom from DFT.

For that composition the database predicts fcc Al with Al₆Mn, Al₁₂Mn and 0.7 mol.% Al₃Zr below 800 K, a liquidus near 1088 K with Al₄Cr as the primary phase, and Scheil solidification ending at 926 K. These are binary-plus-Al-Cr-Mn extrapolations.

The database itself is not redistributed here. It is free to download from [MatCalc's open databases page](https://www.matcalc.at/index.php/databases/open-databases).

### 6. AtomisticSkills

I used AtomisticSkills the way it is meant to be used: as an agent reading its `SKILL.md` procedures and running its scripts and tool servers. Outputs are in [`results/atomisticskills/`](results/atomisticskills/).

- **CALPHAD skills work, within narrow limits.** `mat-calphad-phase-diagram` drew the Al-Zr diagram from two open databases (COST507, shipped with pycalphad, and the cleaned MatCalc file) in about 80 s each, and `mat-calphad-property-diagram` drew phase fractions for Al-0.2Zr in 22 s. Both are binary only, with no Scheil mode and no way to exclude a phase. The MatCalc file has a duplicate fcc phase (`FCCAL`), so the phase-fraction plot shows the matrix switching phase at 415 K, which is an artefact.
- **The cluster expansion chain runs end to end.** Following `ml-cluster-expansion`: its sampler enumerated 400 ordered fcc Al-Zr structures of up to 16 atoms; I kept the 101 with at most 37.5 at.% Zr and added L1₂, D0₂₂ and D0₂₃ by hand; its MACE tool relaxed all 104 at fixed cell (an hour on the shared CPU); its trainer fitted 21 cluster interactions with a cross-validation error of 10 meV/atom.
- **What that expansion can and cannot tell us.** On the fixed cubic lattice, L1₂ is the ground state at Al₃Zr, with D0₂₃ 25 and D0₂₂ 104 meV/atom above it: the coherent constraint is what favours L1₂ in the matrix. But the dilute end is poorly described. For the most dilute training structure (one Zr in 16 sites) the energy to dissolve a Zr atom from L1₂ is 0.46 eV in the fixed-cell data and 0.41 eV in the fitted expansion, against 0.56 eV from the relaxed 108-atom cell of section 3. The expansion also misses D0₂₃ by 30 meV/atom. A solvus from it would be about ten times too high at 700 K. The skill's instruction to fix the cell suits ionic conductors, its home ground, better than a metal with a 12% atomic-size mismatch.
- **The Monte Carlo step did not give a phase boundary.** `mat-grand-canonical-mc` on 216 sites, 3 temperatures and 41 chemical potentials took 35 minutes on the shared CPU. Over the chemical-potential window I chose, the composition stayed between 18 and 24 at.% Zr at every temperature, so the sweep never left the ordered phase. I did not have time to widen it.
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

### Notes for anyone running atomate2 with potentials

These cost time in this session:

1. **Phonon supercell size.** atomate2's default (`min_length=20` Å) gives 500- to 800-atom supercells for these phases, too large for this CPU. At 12 Å (108 atoms) MatterSim showed false instabilities in L1₂ Al₃Zr near the zone centre; at 16 Å (256 to 400 atoms) they vanished.
2. **The quasi-harmonic flow rejects volumes on numerical noise.** It discards a volume if any phonon frequency is below −0.001 THz. The acoustic modes at the zone centre come out at −0.001 THz with a double-precision potential and −0.005 to −0.014 THz with a single-precision one, so every volume was rejected. Set `tol_imaginary_modes` (0.05 THz here) in the phonon maker's `generate_frequencies_eigenvectors_kwargs`.
3. **Its quantities are per formula unit, not per cell.** D0₂₃ Al₃Zr has 8 sites and 2 formula units, and I halved its entropy before noticing.
4. **`from_force_field_name` relaxes to 10⁻⁵ eV/Å.** For a 108-atom solute cell that relaxation took about 15 of the run's 19 minutes on the shared CPU.
5. **Each job loads its own copy of the potential**, 3 to 10 s each. For hundreds of small jobs in one process, cache the calculator (`cache_atomate2_calculators` in [`mlip_calculators.py`](scripts/mlip_calculators.py)).
6. **Potentials outside atomate2's list** load through `force_field_name={"@module": ..., "@callable": ...}`.

## What Edison's literature reviews add

Four Edison Scientific tasks ran alongside the calculations. The answers, their references and nine summary tables are in [`edison-trajectories/issue-307-atomistic-tools/`](../edison-trajectories/issue-307-atomistic-tools/). The points below are Edison's, with its citations in those files. I have not checked its sources myself.

**First-principles data into CALPHAD** ([answer](../edison-trajectories/issue-307-atomistic-tools/dft_mlip_to_calphad.md), [priority table](../edison-trajectories/issue-307-atomistic-tools/artifacts/dft_mlip_to_calphad__prioritized-atomistic-calculation-portfolio.md)):

- The established inputs are 0 K formation enthalpies of compounds and sublattice end-members, mixing enthalpies of disordered solutions from special quasirandom structures, and phonon free energies, handed to ESPEI or DFTTK. Liquid thermodynamics is the expensive, uncertain end and is best left to assessed databases.
- Its ranking for a small group: (1) DFT formation enthalpies of the competing compounds, about 100 CPU-hours per small compound; (2) potentials for screening only; (3) mixing enthalpies; (4) phonons where entropy could reverse a close ordering; then interfaces, diffusion and liquids.
- It warns that universal potentials are "inadequate for unvalidated close polymorph ordering". The Al₃Zr result above is an instance.

**Has anyone built CALPHAD descriptions from universal potentials?** ([answer](../edison-trajectories/issue-307-atomistic-tools/precedent_mlip_calphad.md), [evidence table](../edison-trajectories/issue-307-atomistic-tools/artifacts/precedent_mlip_calphad__foundation-mlip-calphad-evidence.md)) Yes, since 2024, mostly with the ATAT-based PhaseForge and ESPEI, on binaries such as Pt-W, Cu-Zr, Ni-Re and Al-Zn. Edison's reading is that one-shot databases from potentials are poor (for Cu-Zr, 0.35 to 0.56 phase recall across eight potentials) and become useful only after refinement against measured phase equilibria. No aluminium-rich system with metastable precipitates is among them.

**Reference values** ([answer](../edison-trajectories/issue-307-atomistic-tools/reference_values_al_zr_mn_cr_sc.md), three tables in [`artifacts/`](../edison-trajectories/issue-307-atomistic-tools/artifacts/)): the DFT and experimental numbers used as references in this note. Edison flagged several of its own extractions as ambiguous between "per formula unit" and "per mole of atoms" (the Al-Zr calorimetry of Maciąg 2018), and could not retrieve the Wolverton and Ozoliņš 2006 table of solution enthalpies. I used only the values it gave without that caveat.

**Agentic tools** ([answer](../edison-trajectories/issue-307-atomistic-tools/agentic_atomistic_tools.md), [adoption table](../edison-trajectories/issue-307-atomistic-tools/artifacts/agentic_atomistic_tools__alloy-lab-agent-adoption-matrix.md)):

- Benchmarks put agents at 66 to 90% on well-specified single computational tasks, and most failures of multi-step workflows are scientific rather than operational: plausible, unconverged results. MatClaw's own paper shows this (a Curie temperature of 230 ± 35 K from under-equilibrated runs, 261 ± 10 K after a convergence checkpoint was added).
- The consistent recommendation is a workflow library with provenance (atomate2, AiiDA, pyiron) as the execution layer, with the agent on top for planning and error handling.
- The one published agent that drives CALPHAD for additive manufacturing wraps Thermo-Calc's TC-Python in tool servers and feeds a melt-pool model (Pak et al. 2026). No paper shows an agent driving pycalphad or ESPEI.
- Its conclusion for this lab: "the central bottleneck is not workflow orchestration but the thermodynamic models themselves".

The pickled PaperQA document stores of the four tasks (50 to 145 MB each) are not in the repository. They hold parsed publisher full text, and two exceed GitHub's file limit. [`artifacts/manifest.json`](../edison-trajectories/issue-307-atomistic-tools/artifacts/manifest.json) lists their storage IDs.

## Recommendation

**Use atomate2 as the lab's atomistic layer, with potentials for screening and phonons and DFT for the few energy differences that decide phase stability.** In order:

1. **Now, at no cost.** Keep the scripts here as the starting point. Add `MP_API_KEY` (free) to the repo secrets so the Materials Project tools work. Use the cleaned MatCalc database with pycalphad for first-pass screening, knowing it extrapolates every Zr-containing ternary.
2. **First DFT target, once VASP and a cluster are available: the Al₃Zr polymorphs.** L1₂, D0₂₂ and D0₂₃ with one consistent setup, then the same with Sc, Ti and Hf on the Zr site. These are 4- to 8-atom cells, minutes each. Combined with potential phonons they give the metastable L1₂ solvus, which the open database understates by a factor of about three at ageing temperatures. Compare the result with TCAl before relying on it.
3. **Second target: the missing ternaries.** Substitution energies of Mn and Cr in Al₃Zr and of Zr in Al₆Mn, Al₁₂Mn and Al₄₅Cr₇, which are the end-member energies a CALPHAD model of Al-Mn-Zr and Al-Cr-Zr needs. The potential calculation in section 3 is the template; DFT confirms the two or three numbers that matter.
4. **Leave to Thermo-Calc:** liquids, Scheil solidification, anything with Cr-Zr, and the Mn and Cr compound energies, where DFT itself is not trustworthy.
5. **Do not report a potential's result without a check.** One potential here matched experiment and another missed by 0.3 eV and 4 k_B on the same quantity. Validate against DFT or a measurement for each new phase, and run at least two potentials.
6. **Agents:** load AtomisticSkills into Claude Code sessions for its procedures, and treat atomate2 as what executes. Skip MatClaw for now. Ask the FORUM-AI group about DataBridge access.

What that needs from the lab:

| Need | For |
|---|---|
| `MP_API_KEY` as a repo secret, passed in `claude.yml` | Materials Project tools in AtomisticSkills, `mp-mcp`, atomate2 examples |
| A VASP licence, pseudopotentials and a cluster allocation, with jobflow-remote and a MongoDB | Steps 2 and 3 |
| A GPU runner or workstation | Melting points, liquids, large cells |
| `HF_TOKEN` with access to `facebook/UMA` | Testing the UMA and eSEN potentials, which are gated and which I could not run |
| A DataBridge key | Testing DataBridge |

## Limits of this exploration

- No DFT was run. Every "DFT" number is from Materials Project or from the literature through the Edison review.
- The assessed CALPHAD values are from one open database, not TCAl. Where it and the potentials disagree, I do not know which is closer to experiment, except where an experimental value is quoted.
- Finite-temperature results are for one potential (MACE-MPA-0), harmonic or quasi-harmonic, with no anharmonic or electronic terms. The MatterSim quasi-harmonic runs did not finish; its elastic and solvus results did.
- The potentials were trained on spin-polarized PBE data and carry no explicit magnetism (except CHGNet). Everything about Mn and Cr inherits that.
- The MatClaw assessment rests on its tests and source, not on a live run.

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

$A analyze_solutes.py --solutes-dir $R/solutes --per-entry $R/formation_energy_per_entry.json \
     --calphad $R/calphad_reference.json --solvus-dir $R/solvus -o $R/solutes_summary.json
$A make_tables.py --results $R          # the tables in this file
$A make_figures.py --results $R --out ../figures
```

Wrap any potential run in `./capped.sh 6G ...` to put it under a memory cap. The relaxation, solute, solvus and property scripts save as they go, so an interrupted run resumes.

| Files | What they hold |
|---|---|
| [`results/mp_reference.json`](results/mp_reference.json), [`mp_elements_extra.json`](results/mp_elements_extra.json) | Materials Project structures and DFT stability data (CC BY 4.0) |
| [`results/relax/`](results/relax/) | One line per relaxed structure and potential, with the final structure |
| [`results/formation_energy_summary.json`](results/formation_energy_summary.json), [`formation_energy_per_entry.json`](results/formation_energy_per_entry.json) | Errors against DFT and hull analysis |
| [`results/props/`](results/props/), [`phase_properties.json`](results/phase_properties.json) | Quasi-harmonic and elastic results |
| [`results/solutes/`](results/solutes/), [`solvus/`](results/solvus/), [`partitioning/`](results/partitioning/), [`solutes_summary.json`](results/solutes_summary.json) | Dilute solutes, the first-principles solvus, partitioning |
| [`results/calphad_reference.json`](results/calphad_reference.json), [`calphad_al_mn_cr_zr.json`](results/calphad_al_mn_cr_zr.json), [`calphad_with_computed_compounds.json`](results/calphad_with_computed_compounds.json) | CALPHAD values from the MatCalc open database |
| [`results/atomisticskills/`](results/atomisticskills/) | Outputs of the AtomisticSkills runs |
| [`results/speed/`](results/speed/) | Potential timings on the runner |
