# CFD of the argon cross-flow (OpenFOAM)

**Contents:** [1. The prompts](#1-the-prompts) · [2. How the model was set up (PR 266)](#2-how-the-model-was-set-up-pr-266) · [3. Scripts (permalinks)](#3-scripts-permalinks) · [4. The commands, tool, machine and run time](#4-the-commands-tool-machine-and-run-time) · [5. How the plots were made](#5-how-the-plots-were-made) · [6. Headline numbers](#6-headline-numbers) · [7. Checks that caught a wrong number or a wrong assumption](#7-checks-that-caught-a-wrong-number-or-a-wrong-assumption) · [8. Failure modes in running it](#8-failure-modes-in-running-it) · [9. The other CFD in PRs 281 and 294](#9-the-other-cfd-in-prs-281-and-294) · [10. What another group needs](#10-what-another-group-needs) · [11. Literature check (2026-12-02)](#11-literature-check-2026-12-02)

How the gas-flow CFD of the desktop LPBF chamber was set up, run, plotted and corrected, from the record of issue #260
and PRs #266 (main machine), #281 (monitoring) and #294 (fast track). All runs were CPU-only, on GitHub Actions
runners, inside Claude Code sessions. *Branch head* below means PR 266's head, `61c286c5f133170b100a91d36a87404ca5798e33`.

## 1. The prompts

The CFD was not asked for by name. The prompt
([7030220919](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/266#issuecomment-7030220919), 2026-11-20 04:15 UTC):

> "`@claude` run a variety of follow up simulations, checks, and passes. See if you can get some machining-aware software having a look at these. Consider what would be standard available at the prototyping lab in terms of tools, bits, etc. and add an optional BoM for tools (and what machines would be required). Run mujocu, powder spreading simulations and theories, run Edison queries to get a second opinion on things, and look up adjacent/related domains, anecdotes, pain points of similar systems, etc. to help with gotchas and such. Make sure you're simulating every step of every assembly, usage, maintenance, swap out, etc. type of operation. Make sure you're getting real parts wherever possible. Make sure things that are meant to be sealed are sealed properly. Use shigley equations, heat transfer theory and simulations, CalculiX, and anything else that would help catch issues and enhance performance before we buy and build. You can spend several hours on this and install what you'd like. Also comment on a new cost if we go with used parts and also if we swap out McMaster and similar parts with cheaper (not necessarily lower quality) equivalents from other sources. You can use one of the Pis in headed chromium with mouse automation as needed."

Claude added the CFD itself. Its tracking comment
([7030227187](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/266#issuecomment-7030227187)) lists
"- [ ] *(running)* CFD of the argon cross-flow (OpenFOAM). Added because Edison ranked gas flow as its #2 risk".
That run died (section 8). The retry was "`@claude` looks like the job quit early. Try again"
([7041092299](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/266#issuecomment-7041092299)).

Round 6 re-ran it. Round 5's report said "**Gas flow:** the outlet now drains at the slot's left end, so the CFD needs a re-run." ([7115502251](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/266#issuecomment-7115502251)); the
next prompt began "`@claude` do ALL the things you said you didn't get to or skipped in https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/266#issuecomment-7115502251" ([7148602067](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/266#issuecomment-7148602067)).
PR 294's fast-track CFD came from "`@claude` quite lazy. Plan ahead so you'll use full 6 hrs, install and run what you need, etc. Run in parallel without running out of memory, etc." ([7213184941](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/294#issuecomment-7213184941)).

## 2. How the model was set up (PR 266)

Source: the `make_case.py` docstring and
[`gas-flow.md`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/61c286c5f133170b100a91d36a87404ca5798e33/desktop-lpbf/gas-flow.md) §2.

- **Geometry: no STL, no snappyHexMesh.** `make_case.py` reads the CadQuery model's parameter dict as text (the
  `P = dict(...)` block of `cad/lpbf_low.py`, plus `cad/module_params.py`), so CadQuery isn't needed to build the case.
  Every gas space and every part standing in the gas is an axis-aligned box; round holes become squares of equal area.
- **Mesh:** a rectilinear hex grid whose lines fall on every box edge, one blockMesh block per grid box, solid boxes
  left out. Cells 1 mm in z from the floor to z = 14 (first cell centre 0.5 mm), 2 mm through the slot, 3 mm elsewhere;
  coarse = every spacing x 1.5. Coarse 173k cells, fine 427k. `checkMesh`: zero non-orthogonality and skewness.
- **Gas:** argon at 25 C and about +10 mbar, rho 1.65 kg/m3, mu 22.6 uPa s, isothermal. Constants in the scripts.
- **Boundary conditions:** `flowRateInletVelocity` at the KF-25 inlet port, 115 L/min at the design point (2.0 m/s
  mean in the 120 x 8 mm slot); fixed pressure at the outlet KF-25 port; `noSlip` walls; inlet turbulence 5 %, mixing
  length 0.07 x 25.4 mm; Spalding wall functions. The gas knife is drawn as a body only and is off in every case.
- **Solver:** steady `simpleFoam`, k-omega SST, linearUpwind for U. Coarse 1,500 iterations; fine 600 more, started
  from the coarse field with `mapFields`. The slot Reynolds number is about 1,200 (transitional), a stated limit.
- **Variants:** `--variant fix` adds perforated plates in both slots as Darcy-Forchheimer porous zones (about 25 %
  open, K about 18), a 35 mm outlet channel with a KF-40 boot, and a 100 x 4 mm upper slot under the lid.
- **Particles:** in Python on the frozen steady field, not in OpenFOAM. Spatter 50/100/150 um with drag and an
  assumed 1-6 m/s launch; condensate as tracers with a random walk on nu + nu_t/0.7. The powder pick-up threshold is
  Shao and Lu (2000) for 20-63 um Al spheres.

## 3. Scripts (permalinks)

First version, commit [`1e50ce5`](https://github.com/vertical-cloud-lab/digital-alloy-lab/commit/1e50ce599051db0fa93e59d82a46f4fff7705a3a) (2026-11-20 15:13 UTC):
[`make_case.py`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/1e50ce599051db0fa93e59d82a46f4fff7705a3a/desktop-lpbf/analysis/cfd/make_case.py), [`run_case.sh`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/1e50ce599051db0fa93e59d82a46f4fff7705a3a/desktop-lpbf/analysis/cfd/run_case.sh), [`post.py`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/1e50ce599051db0fa93e59d82a46f4fff7705a3a/desktop-lpbf/analysis/cfd/post.py).
Round 6 versions (plenums read from the model, 2 MPI ranks), at the branch head:
[`make_case.py`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/61c286c5f133170b100a91d36a87404ca5798e33/desktop-lpbf/analysis/cfd/make_case.py), [`run_case.sh`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/61c286c5f133170b100a91d36a87404ca5798e33/desktop-lpbf/analysis/cfd/run_case.sh), [`post.py`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/61c286c5f133170b100a91d36a87404ca5798e33/desktop-lpbf/analysis/cfd/post.py).

## 4. The commands, tool, machine and run time

OpenFOAM v2406 from the Docker image `opencfd/openfoam-run:2406` (run_case.sh, gas-flow.md §9); no source build, no
apt. The 2026-11-20 commands, from gas-flow.md §9:

```bash
M=desktop-lpbf/analysis/cfd
/tmp/venv/bin/python $M/make_case.py --res coarse --iters 1500 --out /tmp/cfd/coarse --cad-dir /tmp/cfd-work/cad
/tmp/venv/bin/python $M/make_case.py --res fine --iters 600 --out /tmp/cfd/fine --cad-dir /tmp/cfd-work/cad
$M/run_case.sh /tmp/cfd/coarse                     # 1,500 iterations: ~21 min at 1.5 CPUs
$M/run_case.sh /tmp/cfd/fine map /tmp/cfd/coarse   # 600 iterations from the coarse field: ~22 min
# fix140 / fix200: make_case.py --res coarse --variant fix --q-lpm 140|200 --upper-lpm 30|40 --iters 800, run_case.sh
/tmp/capmem 3 /tmp/venv/bin/python $M/post.py --fine /tmp/cfd/fine --coarse /tmp/cfd/coarse --variant /tmp/cfd/fix140 --variant /tmp/cfd/fix200
```

`run_case.sh` runs `blockMesh`, `checkMesh` and `simpleFoam` in one `docker run --rm --memory=3g --cpus=1.5`
(2026-11-20, serial). From round 6 ([`502f680`](https://github.com/vertical-cloud-lab/digital-alloy-lab/commit/502f6806421340dba7b099e8697d4923a7c8cfd3))
it is `--memory=4g --cpus=2`, `decomposePar` (scotch), `mpirun -np 2 simpleFoam -parallel`, `reconstructPar -latestTime`.

- **Machine:** a GitHub Actions runner with 4 cores and 15 GB (rerun_all.sh header; comment 7041099336). No GPU.
- **Run time:** coarse 1,500 iterations about 21 min serial at 1.5 CPUs, 16 min on 2 ranks (502f680); fine, 600
  iterations from the coarse field, about 22 min; `fix` variants 10-12 min each; `post.py` 2-3 min and a few hundred
  MB per case (gas-flow.md §9). In round 6 the runner also carried seven other jobs (load 9-16 on 4 cores): coarse
  cases took 9-16 min, fine ones 14-22 min (gas-flow.md §0.3).
- **One-step re-run:** `cfd_coarse` in [`rerun_all.sh`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/61c286c5f133170b100a91d36a87404ca5798e33/desktop-lpbf/analysis/rerun_all.sh), under a 4 GB cap.

## 5. How the plots were made

No ParaView. `post.py` reads each case with pyvista's `OpenFOAMReader` (`case.foam`), puts the cell values back on the
rectilinear grid, and samples them with scipy's `RegularGridInterpolator`. Matplotlib (Agg) draws speed maps with
`streamplot` at 3, 10, 60 and 115 mm (`planes_*.png`), the x = 0 mid-plane (`midplane_*.png`), floor shear with the
Shao and Lu thresholds as `tricontour` lines (`floor_shear_*.png`), particle fates (`particles_*.png`) and coarse/fine
profiles (`profiles_mesh_check*.png`). Examples: [mid-plane, fine mesh](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/1e50ce599051db0fa93e59d82a46f4fff7705a3a/desktop-lpbf/analysis/out/cfd/midplane_fine.png); [as drawn against the changes](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/1e50ce599051db0fa93e59d82a46f4fff7705a3a/desktop-lpbf/analysis/out/cfd/compare_variants.png);
[round 6, outlet left against the mirrored control](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/61c286c5f133170b100a91d36a87404ca5798e33/desktop-lpbf/analysis/out/cfd/compare_outlet_r6.png).

## 6. Headline numbers

From gas-flow.md §1 (2026-11-20, fine mesh) and §0.1 (round 6), at the branch head:

- **As drawn, 115 L/min:** 1.2-2.0 m/s at 3 mm over the 75 mm plate, mean 1.5 m/s; none of it at the 2.5 m/s target.
  Above about 20 mm the gas flows back: one slow vortex fills the chamber and passes under the cover slide. The inlet
  slot runs 2.8 m/s in the middle and 1.4 m/s at the ends; 0.47 kPa flange to flange; bed shear 0.07 Pa mean on the
  plate, against a 0.05-0.12 Pa pick-up threshold for 63 um Al.
- **The fix** (perforated slots, 35 mm outlet, 200 + 40 L/min): 2.6-3.3 m/s at 3 mm over the whole plate, 0.59 kPa
  (coarse). Round 6: 2.94 m/s coarse and 2.96 m/s fine, all of the plate at 2.5 m/s or more, 0.59-0.61 kPa.
- **Design change:** BOM line G4 (blower) went to 140-200 L/min at 1.5-3 kPa (comment
  [7041099336](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/266#issuecomment-7041099336)), then to
  180-250 L/min at about 2.5-4 kPa ([`5c25479`](https://github.com/vertical-cloud-lab/digital-alloy-lab/commit/5c25479b4d0ca8a263b8eec91f29af2143eba703)).

## 7. Checks that caught a wrong number or a wrong assumption

1. **The design point missed its own target.** The README's 115 L/min (2.0 m/s in the slot) was meant to meet the
   design review's 2.5 m/s over the plate; the CFD gave 1.5 m/s. It also found `budgets.py` on an older 70 x 8 mm
   nozzle (67 L/min) and the BOM blower at 60-100 L/min, both below the design point (gas-flow.md §1-§2).
2. **More flow alone was not the fix.** Bed shear goes about as Q^1.8 *(estimate)*, so 200 L/min through the bare slot
   would lift every size in the 20-63 um cut; the fix became a thicker, screened jet (gas-flow.md §1 item 6).
3. **Mesh and repeat checks.** Coarse against fine (gas-flow.md §4): pressure drop and slot split within 1.3 %, the
   jet's upstream edge 24 % apart; a Richardson estimate gives about 1.7 m/s at the centre, so the conclusion held.
   Round 6 repeated it for the fix: within 1-4 % ([`71429ef`](https://github.com/vertical-cloud-lab/digital-alloy-lab/commit/71429efa50c02d4c9ac4c24306d2104d8b6ca81f)).
   A re-run on 2026-11-21 matched all 122 metrics, 0.00 % change ([`0e4b60b`](https://github.com/vertical-cloud-lab/digital-alloy-lab/commit/0e4b60b84b78cfce7945e263c1bd0bc47181a858);
   "CFD, DEM | identical to the committed results", [7051629464](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/266#issuecomment-7051629464)).
4. **The CFD drew a stale outlet.** Round 5 moved the outlet boot from x +86 to x -86, but `make_case.py` had the
   plenums typed in, so a plain re-run would have repeated the old layout. Caught when round 6 set out to re-run it.
   Fix: read both plenums from `lpbf_low.py`'s own `box()` expressions, and `--outlet-end` to mirror the boot for a
   control run ([`502f680`](https://github.com/vertical-cloud-lab/digital-alloy-lab/commit/502f6806421340dba7b099e8697d4923a7c8cfd3)).
   The control matched the 2026-11-20 run (466 against 467 Pa, the same 84 % split), so the changes came from the
   move, not the new scripts. `post.py`'s boot probes (fixed at x = +86) and a shear number gas-flow.md §5 quoted
   but `cfd.json` never stored were fixed in the same pass (§0.1-§0.2).
5. **A recommendation reversed.** On 2026-11-20 the upper slot "didn't reduce the condensate reaching the recess", so
   §7 item 4 said not to add it. In round 6, with the screens and without it, 9-16 % of the risen condensate entered
   the slide recess on both meshes, against 0.2-0.5 % with it: item 4 was reversed
   ([`5c25479`](https://github.com/vertical-cloud-lab/digital-alloy-lab/commit/5c25479b4d0ca8a263b8eec91f29af2143eba703),
   [`d7f138a`](https://github.com/vertical-cloud-lab/digital-alloy-lab/commit/d7f138a70aad57010ad32650c891ac0af326cfef)).
   The KF-40 port also no longer fit at the left end ([7148609990](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/266#issuecomment-7148609990)).
   Mesh-sensitive fractions are given as ranges: recess entry was 6.2 % coarse and 2.1 % fine, read as "no better,
   possibly a few times worse" (§0.1).

## 8. Failure modes in running it

- **The first run quit early.** Run [44673179904](https://github.com/vertical-cloud-lab/digital-alloy-lab/actions/runs/44673179904)
  started at 04:15 UTC. Its log ends at 05:42:03 with `Process completed with exit code 143` and `The runner has
  received a shutdown signal`; cleanup then killed an orphan `docker` process. No timeout was hit. The retry's
  diagnosis ([7041099336](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/266#issuecomment-7041099336)):
  "**Why the first run stopped:** its runner was shut down 86 minutes in, at 05:42 UTC, with no timeout. It had OpenFOAM, the DEM, MuJoCo and several CAD sweeps running at once on 4 cores and 15 GB, so it most likely ran out of memory. This run capped every simulation's memory; it peaked at 8.2 GB and never touched swap."
  The log hides tool output (`show_full_output: false`), so out-of-memory is inferred. No CFD from the dead run was committed; the
  retry ([44747064389](https://github.com/vertical-cloud-lab/digital-alloy-lab/actions/runs/44747064389), 2 h 20 min)
  ran it again and committed it at 15:13 UTC.
- **The fix: one heavy job at a time, each under a cap:** Docker's `--memory` for OpenFOAM, `/tmp/capmem <GB>` for
  Python. `capmem` was written inside the sessions (a `systemd-run --user --scope -p MemoryMax=...` one-liner); its
  text is in [tools-and-versions.md](tools-and-versions.md#memory-caps-what-kept-the-runner-alive).
- **Steady RANS does not fully converge here.** U residuals stalled near 3e-3 because the upper vortex wanders, and
  near-bed probes drifted 3-5 % over the last 500 iterations (gas-flow.md §8). Report ranges.

## 9. The other CFD in PRs 281 and 294

- **PR 281:** [`make_case_plume.py`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/6d1a786d67a67e13ed6dac2c889cd1ee71517482/desktop-lpbf/analysis/monitoring/plume/make_case_plume.py) imports PR 266's `make_case.py` and adds the camera viewports and a purge;
  [`guard_cfd.py`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/6d1a786d67a67e13ed6dac2c889cd1ee71517482/desktop-lpbf/analysis/monitoring/cooling/guard_cfd.py) is a buoyantSimpleFoam (k-epsilon) case of the laser guard's air,
  with parts voxelised from the model and the polyMesh written directly. Same v2406 image.
- **PR 294 (fast track) meshed differently.** [`geom.py`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/555a01d39707b8a14c54dfca2646d21931631c85/desktop-lpbf/fast-track/analysis/cfd/geom.py)
  fuses the CadQuery model's gas-bounding solids into one ASCII STL with named regions;
  [`run_case.sh`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/555a01d39707b8a14c54dfca2646d21931631c85/desktop-lpbf/fast-track/analysis/cfd/run_case.sh)
  runs blockMesh, surfaceFeatureExtract, snappyHexMesh, topoSet, createPatch and checkMesh (237,541 cells, 3 prism
  layers on the bed, 70 s). Solvers: simpleFoam, scalarTransportFoam (passive O2), rhoReactingBuoyantFoam (buoyant
  purge), buoyantSimpleFoam (200 C bed). Plots: pyvista `sample` onto a `RectilinearGrid`, then matplotlib. The FT-1
  jet crosses the 30 mm build area at 2.6-2.7 m/s; a low diffuser and high vent purge to 1000 ppm in 2.6 min, against
  33-50 min through the nozzle ([`results.md`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/555a01d39707b8a14c54dfca2646d21931631c85/desktop-lpbf/fast-track/analysis/out/cfd/results.md)).
  What went wrong there:
  - The first session ran out of credits and its workers' worktrees were deleted; the retry rebuilt the uncommitted
    CFD scripts by replaying their Write and Edit calls from the session transcripts
    ([7215694931](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/294#issuecomment-7215694931),
    [`cec2f61`](https://github.com/vertical-cloud-lab/digital-alloy-lab/commit/cec2f6199193e298655df5b3f8f3181935c55482)).
  - scalarTransportFoam v2406 solves a field named `T`, so the O2 field was renamed from `c` (`cec2f61`); a deferred
    limitedLinear01 correction cut its solve from 100-1000 to 20 iterations a step ([`d4ef707`](https://github.com/vertical-cloud-lab/digital-alloy-lab/commit/d4ef707b50fe012b94cdc7bf68a854f83f376e6a)).
  - Air flowed back in at the top of a 20 mm vent (0.3 Pa head against 0.15 Pa drive), so the exhaust was made outflow-only ([`69e1309`](https://github.com/vertical-cloud-lab/digital-alloy-lab/commit/69e130990af2c2a6b024acd91facb965ddf2f35d)).
    The purge mesh check (33k against 237k cells) moved the nozzle-only purge from 33 to about 50 min to 1000 ppm ([`a44fa98`](https://github.com/vertical-cloud-lab/digital-alloy-lab/commit/a44fa980caa509e0b33b4c68cf2a117ee82ab178)).

## 10. What another group needs

- Docker and `opencfd/openfoam-run:2406` for the solver. Python 3.12 with numpy, scipy, matplotlib and pyvista,
  pinned in [`requirements.txt`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/61c286c5f133170b100a91d36a87404ca5798e33/desktop-lpbf/analysis/requirements.txt).
  CadQuery only for PR 294's STL route.
- Your chamber as boxes: replace `make_case.py`'s `geometry()` with your own, or take PR 294's STL and snappyHexMesh
  route. **Untested** on any other model.
- 2 CPUs and 3-4 GB per case, no GPU: 10-22 min per case at 170k-440k cells, plus 2-3 min of post-processing. Run one
  case at a time on a 4-core, 15 GB runner, under a memory cap, and commit results as they land.
- Before trusting it: a coarse/fine pair, a control run whenever the scripts change, and the velocity map gas-flow.md
  §8 asks for (hot-wire or vane at 1, 3 and 10 mm over the plate). Nothing here has been measured.

## 11. Literature check (2026-12-02)

From Edison's `lpbf_design_checks` answer ([`edison-trajectories/skills-pr312-check/`](https://github.com/vertical-cloud-lab/digital-alloy-lab/tree/claude/issue-310-20261202-0409/edison-trajectories/skills-pr312-check)) and a manual search on 2026-12-02. Every DOI below was checked against Crossref.

- **The 2.5 m/s target is supported.** Reijonen et al. 2020, an SLM 125 HL in argon
  ([10.1016/j.addma.2019.101030](https://doi.org/10.1016/j.addma.2019.101030)): porosity stayed below 0.1 % at
  2.5 m/s and above, and rose steeply at 2 m/s and below. Their figure is the nominal velocity in the inlet pipe, not a
  mean over the plate, so it guides the target but isn't a like-for-like limit.
- **Published velocities come from different heights.**
  - On a commercial machine, NIST measured a peak of about 3.5 m/s at the nozzle (25 mm up) and at most about 2 m/s
    at 10 mm above mid-plate (Weaver et al. 2021, [10.6028/NIST.AMS.100-43](https://doi.org/10.6028/NIST.AMS.100-43)).
  - Below 1 m/s gave large lack-of-fusion pores on an EOS M290 (Shen et al. 2020,
    [10.1007/s11837-020-04020-y](https://doi.org/10.1007/s11837-020-04020-y)).

  Give the height with every velocity, as the record's "at 3 mm" does.
- **There is an upper bound.** About 4 m/s starts lifting undisturbed powder (316L; Liu et al. 2026,
  [10.1016/j.amf.2026.200404](https://doi.org/10.1016/j.amf.2026.200404)). The fix's 2.6–3.3 m/s at 3 mm is under it.
  For this powder, the bed-shear check against Shao and Lu (2000) is still the closer test.
- **Steady k-ω SST RANS** is common for chamber flow and adequate for mean velocities and recirculation. It doesn't
  resolve unsteady vortices or spatter-flow coupling. No study validating it against time-resolved data in an LPBF
  chamber was found.
