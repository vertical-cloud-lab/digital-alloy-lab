---
name: machine-design-visuals
description: Designs and checks a lab machine before it is built, and makes the visuals that show it. Covers a parametric CAD model assembled part by part, exact interference sweeps, CalculiX FEA (stress, modes, heat), OpenFOAM gas flow, LIGGGHTS powder spreading, robot operations in MuJoCo and FCL, laser spot size, melt-pool estimates checked against published tracks, and an exhaustive interlock-logic check, each with its render, GIF, plot or table, all on a CPU-only 4-core CI runner. Use when asked to design or check a machine before parts are bought, to show how it would be built, used or tended by robots, or to run simulations that catch wrong numbers early. The worked example is a desktop laser powder bed fusion (LPBF) machine.
---

# Machine design visuals, before anything is built

How one lab had Claude Code design, draw and check a desktop LPBF machine in comment-triggered GitHub Actions runs
(2026-11-13 to 11-30; vertical-cloud-lab/digital-alloy-lab issue #260 and PRs #266, #281 and #294), written from the
record: prompts, Actions logs, commits and corrections. Nothing was built, quoted
by a shop or reviewed by a laser safety officer, and no model was checked against hardware. Every number is a design
estimate. The visuals were in the lab's MRS 2026 talk (https://sgbaird.github.io/mrs-2026/, "An agent-designed desktop
LPBF machine", 19:36–26:47). For general CAD renders and how to ask for a visual, use byu-vcl's `cad-renders` and
`visual-requests` skills ([byu-vcl PR 491](https://github.com/vertical-cloud-lab/byu-vcl/pull/491)); this one keeps to
what was specific to this machine.

This is a snapshot of the record as of 2026-12-02. Where it disagrees with the current code, the CAD model or a newer
instruction, follow those and say which one you followed. **Not for** a part that is already built and measured (work
from the measurements), or a render of existing CAD with no design question (byu-vcl's `cad-renders`).

## What you need

- **Compute:** 4 cores and 15 GB RAM, no GPU, if every heavy job runs under a memory cap. Without caps the runner was
  killed at 86 min ([failure-modes.md](failure-modes.md) §1).
- **Software:** Python 3.12 venv with the pinned [requirements](tools-and-versions.md#python-packages-pinned-as-committed)
  (CadQuery 2.8, gmsh, trimesh, manifold3d, python-fcl, MuJoCo 4.0.1, CoACD, pyvista, imageio-ffmpeg); `calculix-ccx`
  (2.21) and Xvfb from apt; OpenFOAM v2406 as the Docker image `opencfd/openfoam-run:2406`; LIGGGHTS 3.8 (install
  route not recorded). See [tools-and-versions.md](tools-and-versions.md).
- **Time:** most single cases take 1–25 min (a cold MuJoCo convex decomposition took 57); a round that re-runs
  everything and renders took 1–6 h of agent time.

## The recipe

Each analysis imports the CAD from step 1, so a design change re-runs everywhere. Each writes a Markdown table of its
numbers next to its pictures (`analysis/out/<model>/`).

1. **One parametric CAD model.** CadQuery; `build()` returns named parts carrying a material, mass, BOM line, assembly
   step and explode offset; bought parts are drawn to vendor dimensions and checked by volume against the vendor's
   CAD, which isn't committed. "no illustrative parts" was a correction. → [cad-assembly.md](cad-assembly.md)
2. **An exact interference sweep** over every machine state and motion sweep, for each configuration (three plate
   sizes here): mesh booleans, confirmed by exact OpenCascade booleans; zero is the pass. The first layout had about 20
   clashes, one a door hinge angle with the wrong sign. → [mujoco-module-swap.md](mujoco-module-swap.md)
3. **Structural and modal FEA** of what holds vacuum, carries optics or spreads powder: gmsh C3D10 meshes straight
   from the CAD solids, CalculiX, one case per process, criterion written into the result table. The first layout's
   optics bridge was 79 Hz against a 100 Hz limit. That limit is a rule of thumb, with no published value for LPBF
   optics mounts, and a galvo's scan and hatch rates can excite tens to hundreds of hertz, so compare the modes with
   those too. → [fea-calculix.md](fea-calculix.md)
4. **Thermal models** of anything heated, with the laser's absorbed power as a load (axisymmetric CAX8 in CalculiX).
   They changed the heaters (1–2 × 40 W never reach 200 °C) and the plate clearance (−36 µm hot). → [fea-calculix.md](fea-calculix.md)
5. **Gas flow over the work zone:** OpenFOAM simpleFoam (k-ω SST) on a blockMesh box grid built from the CAD's
   parameters. At the design point the plate averaged 1.5 m/s and none of it reached the 2.5 m/s target. The target
   fits the literature: porosity rose steeply at 2 m/s and below in Reijonen et al. 2020, and near 4 m/s the gas starts
   lifting powder. Published velocities are taken at different heights, so give the height with every velocity.
   → [cfd-openfoam.md](cfd-openfoam.md)
6. **Powder spreading:** LIGGGHTS DEM of one blade pass on a 0.4 mm periodic slice, gap × speed × cohesion, 11 cases.
   It showed the FEA's 10 N blade load was far above any spreading load, so 10 N was re-read as a jam load. The one
   measured study found about 0.04–0.3 N on a blade this long: 35–240 × below 10 N, not the DEM's ~1000 ×, so the
   DEM's millinewtons may be low. → [dem-liggghts.md](dem-liggghts.md)
7. **Every operation a robot or person must do,** trying up to 12 places the robot could stand: a UR12e on a MiR250 swapping
   the build module, emptying the jar, opening the door. MuJoCo for joint sweeps, door drop and transit; FCL, IK and
   RRT-Connect for the arm, audited every frame. → [mujoco-module-swap.md](mujoco-module-swap.md)
8. **The beam path:** Gaussian (M²) spot from fibre to plate, focus shift through the window and cover slide (3.58 mm
   here), apertures against the scan field. The planned collimator gave 48 µm, not 75; a 2.5 mm one (96 µm) was
   chosen. An `assert` ties the CAD's lens height to the computed shift. → [optics-spot.md](optics-spot.md)
9. **The melt pool,** checked against published single tracks before trusting a power and speed. A 3D conduction
   solve matched six AlSi10Mg track widths within −9 to +10 %, where Rosenthal and Eagar–Tsai were 14–44 % too narrow at 0.917 m/s;
   a second run fitted Eagar–Tsai's absorptivity (0.20) to 15 tracks (rms log error 0.17). The first comparison isn't
   like for like: the 3D model's A (0.35) was fitted to those widths, while the scaling laws took a lower A. Both
   values sit in the 0.17–0.36 measured for AlSi10Mg in conduction mode, and A roughly triples once a track keyholes,
   so don't carry one A across 100–500 W. For AlSi10Mg keyhole limits use Patel et al. 2022's Ke bands, not Gan's
   Ke > 6. → [melt-pool.md](melt-pool.md)
10. **The safety logic:** every input combination (2^24 cases; 0.64 s with numpy when re-run for this skill) and every single fault (49).
    The first version failed twice, which added a second servo contactor and a relay cross-check. A relay-chain model
    found two lid switches in series hide each other's faults: the fault masking that ISO/TR 24119 describes.
    → [interlock-check.md](interlock-check.md)
11. **The build animation and the robot-build video, then an audit of what was drawn,** frame by frame (body pairs
    deeper than 1.5 mm, camera cuts per minute, pan speed, foot slip), before upload. → [cad-assembly.md](cad-assembly.md)

After each design change, re-run the suite in sequence, each step under its own memory cap:
[`rerun_all.sh`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/61c286c5f133170b100a91d36a87404ca5798e33/desktop-lpbf/analysis/rerun_all.sh)
(19 steps). Full re-runs found stale committed numbers more than once (lid safety factor 18 → 5.8, blade sag 3.4 →
5.1 µm, now over its limit).

## Don'ts (each one cost a run here)

- Don't run two heavy solvers or renderers without memory caps. The runner was killed at 86 min
  ([failure-modes.md](failure-modes.md) §1).
- Don't type geometry into an analysis. Import it from the CAD model, or a re-run quietly repeats an old layout (§10).
- Don't trust a number from one route only. Most of the wrong numbers in the
  [table](failure-modes.md#wrong-numbers-the-checks-caught) were caught by a second route.
- Don't draw illustrative parts or made-up motion where vendor CAD or recorded data exist (§13).
- Don't call anything built, measured, quoted or approved by a laser safety officer. Every number here is a design
  estimate.
- Don't leave results only in `/tmp`, which dies with the runner. Push as you go (§7).

## How each visual was made

- **Stills, FEA contours, robot GIFs, build frames:** pyvista `Plotter(off_screen=True)` under
  `xvfb-run -a -s "-screen 0 1920x1080x24"`, software OpenGL (Mesa llvmpipe, per the code comments), no GPU. FEA renders run in a child
  process so VTK's memory never adds to a solve.
- **CFD sections, DEM side views, thermal maps:** matplotlib (Agg). CFD fields read with pyvista's OpenFOAM reader; no
  ParaView. DEM GIF: 40 matplotlib frames, 64-colour Pillow palette, 120 ms a frame.
- **Videos:** frames piped to ffmpeg/libx264 (imageio-ffmpeg's binary when the runner had none). Build animation
  v1–v3: 880×540, 9 fps, CRF 24. Version 4: 3840×2160, 18 fps, CRF 14, 3,132 frames, 62 min in four processes.
  Robot-build video: 1280×720 chapters at 12 fps with PIL panels, 40 min long.
- **Check GIF timing:** `imageio.mimsave(..., duration=0.12)` stored a 0 ms delay in one committed GIF; current imageio
  reads `duration` in milliseconds (found while writing this skill, not in the runs).
- **Uploads** carried the line "Nothing has been built, quoted by a shop, or reviewed by BYU's Laser Safety Officer or
  EHS"; per the PI's rule, public without notifying subscribers for a major change, unlisted for a small one.

## How to ask (what worked here)

- Name the tools and the worry: "run mujocu, calculix, whatever else to check for interference / actual fits, critical
  failure points" ([prompt](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/266#issuecomment-6960904649)).
- Give the time budget and ask for a plan first ("You have a full 6 hrs ... make a plan at the beginning"). A prompt
  without one got a 35-minute pass, and the reply was "quite lazy".
- Hand back the agent's own not-done list: "do these" plus the quoted list. Most replies ended with one.
- Give acceptance tests, not adjectives: "no real clipping in any chapter ... at the same 1.5 mm threshold";
  "1920×1080 at least ... Nothing uncanny". "human looks weird" took three rounds.
- Paste expert feedback whole. A machinist's review moved the chamber from a solid block, 78 % of which became chips,
  to a frame plus a bolted floor plate.
- Put a new topic in its own PR (#281 monitoring, #294 fast track).

Every prompt, verbatim with links, and what followed: [prompts.md](prompts.md).

## Checks that caught a wrong number

The table is at the end of [failure-modes.md](failure-modes.md#wrong-numbers-the-checks-caught). Most were caught by a
second route: a re-run on the current model, a finer mesh or other solver, a hand formula, a vendor's own CAD file, a
frame audit, or a person reading the reply.

## Files

| File | What it covers |
|---|---|
| [prompts.md](prompts.md) | every prompt, verbatim, and what followed |
| [failure-modes.md](failure-modes.md) | runner, credits, memory, rendering and audit failures, with fixes; wrong numbers caught |
| [tools-and-versions.md](tools-and-versions.md) | runner, packages, installs, memory caps, run times per run |
| [cad-assembly.md](cad-assembly.md) | part-by-part build animation, robot-build video, the clipping audit |
| [mujoco-module-swap.md](mujoco-module-swap.md) | interference sweep, MuJoCo checks, robot module swap |
| [fea-calculix.md](fea-calculix.md) | CalculiX structural, modal and thermal models |
| [cfd-openfoam.md](cfd-openfoam.md) | OpenFOAM argon cross-flow over the plate |
| [dem-liggghts.md](dem-liggghts.md) | LIGGGHTS recoater pass |
| [optics-spot.md](optics-spot.md) | beam path and spot size |
| [melt-pool.md](melt-pool.md) | melt pool against measured tracks |
| [interlock-check.md](interlock-check.md) | exhaustive interlock logic and laser-safety numbers |
| [memslot.py](memslot.py) | the shared memory ledger parallel jobs queued on, copied from the record. Run it as `python3 memslot.py <GB> <cmd...>`; it needs the `/tmp/capmem` wrapper from [tools-and-versions.md](tools-and-versions.md#memory-caps-what-kept-the-runner-alive) |
| [evals/](evals/) | three task evals (`evals.json`) and ten trigger queries, five of them near misses (`trigger-evals.json`), in the format of Anthropic's `skill-creator`. **Not run yet** |
