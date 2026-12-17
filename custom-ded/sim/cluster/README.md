# Cluster job specs for the custom copper DED (issue 469)

These jobs are ready to run on BYU's Office of Research Computing (ORC) cluster. **None has been submitted.**
Each family checks one of the fast models in `../stream-gas` and `../wall`, or the conduction melt-pool model in
`../meltpool`, against a higher-fidelity solver, and each one feeds a named design decision. The core-hours are
estimates (see `size_jobs.py`). They could be off by a factor of 2 until the first run measures the real cost
per cell-step.

| Priority | Family (folder) | What the runs answer | Design decision it changes | Runs (priority 1) | Core-h, all (priority 1) |
|---|---|---|---|---|---|
| 1 | O2 species (`o2_species`), rhoReactingBuoyantFoam | O2 at the melt pool for the lab's 4-jet head in open air and inside a chamber at 500 or 100 ppm. The fast model in `../stream-gas` says open air gives about 1,900 to 53,000 ppm, and a 500 ppm chamber plus the nozzle's argon gives 9 to 130 ppm. That chamber value is a floor: Keller's in-chamber data stayed near the chamber level, which points to oxygen carried in by the carrier gas, so the CFD should also run with a carrier stream holding a few hundred ppm. Run O08 reproduces the Keller et al. 2023 measurement first: 6600 ppm, [doi:10.3390/app13169470](https://doi.org/10.3390/app13169470). | Whether the chamber can be purged to 500 ppm instead of 100 ppm: about 19 vs 24 min and 1.9 vs 2.4 std m³ of argon per fill (`../stream-gas/purge.py`). Also whether a trailing shroud could make open-air CuNi possible (O09). | 9 (6) | 621 (423) |
| 2 | Powder stream (`stream_dpm`), DPMFoam | Powder focus, D86 waist and catchment in a 1, 2 or 3 mm pool, against carrier flow (3, 4.5 and 6 L/min), central gas flow, nozzle type (4-jet vs annular) and standoff error (±2 mm). The CFD has no exit divergence, so it shows whether the fast model's 2.1 deg divergence is needed to match measured waists. Includes a coarse/medium/fine mesh check. | Carrier-flow setting and standoff tolerance for the head, 4-jet vs annular head, and the powder catchment efficiency that sets the powder cost per part | 9 (4) | 1007 (318) |
| 3 | Melt pool (`meltpool_lbf`), laserbeamFoam | Pool width, depth and Marangoni flow for a remelt track (no powder): pure Cu with 1 kW blue (450 nm) or 2 kW IR, and NAB and CuNi 70/30 with the design's 1 kW IR. Compared with the conduction model in `../meltpool`. | Laser choice for pure Cu (blue vs 2 kW IR), and the process window for NAB and CuNi at 1 kW IR | 4 (2) | 576 (288) |
| 4 | 3D wall (`wall_ccx`), CalculiX | A 3D check of the bow and residual stress from the 2D plane-stress model in `../wall`, plus a mesh check | Preheat, clamping and plate thickness. Low priority: the 2D model's bows are 0.02-0.34 mm, well inside a machining allowance. | 4 (1) | 190 (30) |
| | **Total** | 26 runs | | 26 (13) | **2,394 (1,059)** |

**Suggested order:**

1. O08, the Keller validation. If it misses 6600 ppm by more than a factor of 2, fix the O2 case before using O01–O07.
2. O04 and O06, the nominal flows in open air and in a 500 ppm chamber.
3. S06 and S02 (mesh check), then S01 and S03.
4. M01 and M03.
5. W01.

The priority-1 set is about 1,060 core-hours, roughly one day on 2–3 nodes. The full table, with cells, tasks
and wall hours per run, is in [`sizing.md`](sizing.md). The inputs are in [`cases.csv`](cases.csv), one row per
run. Each row's `decision` column says what that run is for.

## What each run family is

| Folder | Solver and image | Case | Writes | Post-processing |
|---|---|---|---|---|
| `stream_dpm` | DPMFoam, OpenFOAM v2406 (`docker://opencfd/openfoam-default:2406` via Apptainer) | See note 1 | `make_case.py` | `post.py`, giving D86 per plane, focus, and catchment of injected and of crossing mass |
| `o2_species` | rhoReactingBuoyantFoam, same image. Chemistry off, so the run is non-reacting Ar/O2/N2. | See note 2 | `make_case.py` | `post.py`, giving O2 ppm at each probe and the pool mean within r ≤ 1 mm. For O08 it also reports the error against Keller's 6600 ppm. |
| `meltpool_lbf` | laserbeamFoam, OpenFOAM-10 branch, pinned commit `38dd5fb9`. Built by `build.sh` in `docker://openfoam/openfoam10-paraview56`. | See note 3 | `make_case.py`, starting from upstream's `Plate2D` tutorial | Pool size from the written fields (`fieldMinMax`), plus ParaView |
| `wall_ccx` | CalculiX 2.19 or later. Use `module load calculix`, or a conda-forge `calculix` environment. | See note 4 | `make_deck.py` | `make_deck.py --post mech.dat`, giving the bow of the plate's bottom center line |

Notes:

1. **`stream_dpm` case.**
   - Domain: a box 50 × 50 mm wide from the substrate to the nozzle exit plane, 14 mm above it.
   - Nozzle face: flat to r = 10 mm, with four 1.2 mm jets inclined 27.5 deg, or a 0.6 mm annular gap, and a 5 mm central bore. These are the same estimates as `../stream-gas/stream.py`. Everything outside the nozzle face is open.
   - Gas: argon, kOmegaSST.
   - Powder: the lab C63000 PSD, sieved to 45–150 µm, fed at 5 g/min with `parcelBasisType mass` and stochastic RAS dispersion. Collector rings sit at 12 heights.
   - Mesh: about 1.1M cells on the medium mesh.
2. **`o2_species` case.**
   - Domain: the same nozzle in an 80 × 80 mm box. The gas is isothermal at 293 K.
   - Ambient gas: air in the open-air runs, or argon holding 500 or 100 ppm O2 (with the N2 that came with it) in the chamber runs. The supply argon carries 5 ppm O2.
   - Probes: on the axis and along the substrate.
3. **`meltpool_lbf` case.**
   - Domain: 3D, 5 × 5 × 6 mm, with 75 µm cells (0.36M). The plate runs from y = 1 to 4 mm.
   - Laser: a 1.5 mm spot at 10 mm/s for 0.3 s, starting from a 673 K plate.
   - Absorptivity comes from laserbeamFoam's Drude-Fresnel model. M01 uses an effective electron density, fitted to give A = 0.55 at normal incidence (estimate), because a Drude model cannot represent Cu's interband absorption at 450 nm. `python make_case.py --absorptivity` prints the absorptivity of each row: 0.55, 0.059, 0.110 and 0.132 for M01–M04. The IR values are 1.6–2.5× below the melt-pool study's base values (0.15, 0.18 and 0.22, `../meltpool/README.md`), so either set M02–M04 to those or expect pools that don't fuse.
4. **`wall_ccx` case.**
   - Geometry and mesh: the 60 × 40 × 2 mm wall on the 150 × 150 × 10 mm plate, as a half model with C3D8 elements (20,772 elements, or about 53k on the fine mesh).
   - Heat transfer: a heat-transfer analysis with element birth by 10 mm segment, alternating direction, at the same absorbed power, losses and heater contact as `../wall/thermal.py`.
   - Mechanical: a static J2-plasticity analysis that reads those temperatures. Each segment is born strain-free one step after it is heated.
   - Supports: free, or clamped at \|x\| ≥ 65 mm and then released.

## How to run on ORC

A comment from Sterling with the ORC handle starts the ORC session (see CLAUDE.md, "BYU supercomputer (ORC)").
Run every command as `ssh orc 'bash -lc "<command>"'`. Work in `~/dal_hpc/runs/<thread>-<run id>`, with this
repo's worktree in `./repo`. These steps are written for that layout.

```bash
# once per session: this run's folder and worktree
git -C ~/digital-alloy-lab fetch -q origin && git -C ~/digital-alloy-lab worktree add -q --detach ~/dal_hpc/runs/<thread>-<run id>/repo <commit>
cd ~/dal_hpc/runs/<thread>-<run id>
# once per cluster (shared installs, kept in ~/dal_hpc): solver images and the laserbeamFoam build
module avail apptainer
bash repo/custom-ded/sim/cluster/common/prepare.sh            # pulls the v2406 and OF-10 images (login node, needs network)
bash repo/custom-ded/sim/cluster/meltpool_lbf/build.sh        # laserbeamFoam at the pinned commit
module avail calculix || conda create -y -p ~/dal_hpc/envs/ccx -c conda-forge calculix
# runs: one row, or a whole family as a Slurm array (rows in cases.csv order)
sbatch --export=ALL,CASE_ID=O08,REPO=$PWD/repo repo/custom-ded/sim/cluster/o2_species/run.sbatch
sbatch --array=1-9 --export=ALL,REPO=$PWD/repo repo/custom-ded/sim/cluster/stream_dpm/run.sbatch
sbatch --export=ALL,CASE_ID=M03,REPO=$PWD/repo repo/custom-ded/sim/cluster/meltpool_lbf/run.sbatch
LAYERS=2 sbatch --export=ALL,CASE_ID=W01,REPO=$PWD/repo repo/custom-ded/sim/cluster/wall_ccx/run.sbatch   # deck check first
squeue -u $USER; sacct -j <job id> --format=JobID,State,Elapsed,MaxRSS
```

- **Scheduling.**
  - Set no QOS; ORC chooses.
  - CPU jobs with no constraint land on m8 (Intel). Add `--constraint=zen3` for m12 (AMD).
  - None of these jobs needs a GPU.
  - Set `--ntasks`, `--mem` and `--time` from the row's `ntasks`, `mem_gb` and `wall_h`. Most scripts' defaults are sized for the medium rows; S07 needs `--ntasks=32 --time=16:00:00`.
- **Containers.** There is no Docker on the nodes, so every OpenFOAM step runs through `common/env.sh`, which uses `apptainer exec` (`of_exec`, `of_mpirun`). MPI runs inside the image on a single node.
- **Outputs.**
  - Each case folder ends with `post.json`, plus `PROVENANCE.json` and a row in the run folder's `MANIFEST.csv`.
  - Bring the results back with `scp orc:dal_hpc/runs/<thread>-<run id>/<case>/post.json ...`.
  - Keep reports in the thread short: job ids, counts and summary tables, with no ORC username or home paths.
  - Ask before deleting files on ORC.

## Provenance and archiving (CLAUDE.md, "ORC provenance and archiving")

- **What each job records.** `common/provenance.py start` writes the following, and `finish` adds every file's size and sha256 to `PROVENANCE.json` and appends to the campaign `MANIFEST.csv`:
  - the commit;
  - the command;
  - the Slurm job id;
  - the node type (partition, constraint, CPU model);
  - the UTC start and end;
  - `env.lock`: `module list`, the image sha256 and `pip freeze`, together with its hash.

  Paths are written relative to the case folder or with `~`. User names and the numeric user id are scrubbed, and host names are never recorded.
- **What is kept.**
  - Every write is kept: `purgeWrite 0`, written every 0.01 s of simulated time for OpenFOAM, and every step's temperatures and the final stress field for CalculiX.
  - Slurm logs, solver logs and case dictionaries stay in each case folder.
  - The case generators are in this repo, so the commit plus `cases.csv` reproduces every input.
- **Where it goes.**
  - Up to about 50 MB per campaign (post.json files, the probe and collector `.dat` files, manifests) goes in this repo.
  - Field data is larger: a medium stream case is several hundred MB. It goes in per-job `tar --zstd` bundles of at most 5 GB (`scripts/orc_bundle.sh`), copied back over `ssh orc` and uploaded from the runner to Box and OneDrive.
  - Publish through `orc-data.yml` after a `REVIEW.json`.
  - End each ORC report with the data table that CLAUDE.md asks for.

## What was tested locally (2026-12-16) and what was not

The OpenFOAM tests ran on one core in the OpenFOAM v2406 Docker image. CalculiX 2.21 came from Ubuntu's package.

- **`stream_dpm`, 4-jet (tested).** S02 on a 0.6 mm "smoke" mesh (67k cells). blockMesh, topoSet, createPatch and checkMesh all passed ("Mesh OK"). The inlet patches came out at 4 faces per jet and 52 for the central bore. DPMFoam then ran 210 steps to 2.5 ms with powder:
  - The injected mass was 2.083e-7 kg, equal to 5 g/min × 2.5 ms.
  - The collectors wrote ring data, and `post.py` turned it into D86 per plane. The numbers themselves are meaningless at that mesh and duration: the powder front had only reached 1.5 mm above the substrate.
  - The tests found two problems, both fixed. First, OpenFOAM's default `minParticlesPerParcel 1` silently dropped parcels: at 5 g/min each parcel carries about 0.03 particles, so the smoke runs lost about 94 % of the parcels and 6–27 % of the mass. It is now set to 1e-6. Second, v2406 renamed `patchPostProcessing` to `particlePostProcessing`.
- **`stream_dpm`, annular (not run).** The annular variant (S05) injects powder with `coneNozzleInjection` at a negative cone angle, which makes an inward-converging sheet. That reading comes from the v2406 source, not from a run, so check the first S05 parcels in ParaView.
- **`o2_species` (tested).** O04 on a 0.8 mm smoke mesh (45k cells): meshing passed and the solver ran 35 steps, writing the probes. The test found two missing entries, now added: `fluxRequired p_rgh`, and a species `elements` list that the reader rejects. The solver label in `cases.csv` is now rhoReactingBuoyantFoam (v2406 has no buoyantReactingFoam). The Keller case O08 was generated (1.75M cells) but not run.
- **`wall_ccx` (partly tested).** CalculiX 2.21 ran two short decks.
  - The two-layer deck from before segmenting, with whole-layer heating, ran through the full heat-transfer analysis in 76 s. The wall top reached 136–165 °C at the end of each pass and cooled to 46–56 °C at the end of each dwell, against 43 °C for the 2D model's first-layer interlayer temperature.
  - The first static test read no temperatures and still "converged", with zero displacement. The cause was the file name, now fixed: `*TEMPERATURE, FILE=heat.frd`.
  - With that fixed, a one-layer, one-segment deck ran the heat-transfer analysis in 46 s. The static analysis then read the temperatures, birthed the layer strain-free and cooled it, and reached the final room-temperature step before the 100 s test limit stopped it.
  - The bow after one layer, cooled to the preheat, was 0.46 µm. That is a plausible size next to the 2D model's 0.1 mm after 80 layers (NAB, 200 °C).
  - The segmented 80-layer decks were generated (561 heat steps) but not run.
  - The core-hour estimate scales the local timing (about 9–15 s per heat step on one core for 11k elements) to 21k elements, 561 heat steps and a static analysis about 3× slower: 20–35 core-h, entered as 30.
- **`meltpool_lbf` (not built or run).** `make_case.py` was run against the upstream `Plate2D` tutorial at the pinned commit, and its dictionary edits apply. OpenFOAM-10 is not available on the runner, so the solver was neither built nor run.
- **Not tested:** Apptainer on ORC, the Slurm scripts themselves, MPI decomposition, and `build.sh`.

## Limits of these runs (what they cannot change)

- **`stream_dpm`.** The carrier channel is not meshed. Particles leave at 0.34 × the gas speed (the fast model's channel-drag result, estimate) along the jet axis, and they stick on the substrate, with no rebound.
- **`o2_species`.**
  - The hot pool's buoyant plume and the heated substrate are left out, because the gas is isothermal. A hot plume would mainly change the near-pool flow.
  - The model is RANS with Sc_t = 0.85.
  - The laminar species diffusion uses unity Lewis number.
- **`meltpool_lbf`.**
  - There is no powder, no vaporization mass loss of Mn, Al or Zn, and no beam caustic.
  - The liquid-metal surface tension, its temperature coefficient and the resistivities are estimates (listed in `make_case.py`).
- **`wall_ccx`.**
  - Heat goes in as 10 mm segments, each heated uniformly, the same idealization as the fast model in `../wall`, so peak temperatures under the beam are underpredicted.
  - Hot-strength and modulus curves are the estimated curves in `../wall/props.py`.
