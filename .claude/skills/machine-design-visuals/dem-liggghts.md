# DEM of the recoater pass (LIGGGHTS)

**Contents:** [1. The prompt](#1-the-prompt) · [2. How the model was set up](#2-how-the-model-was-set-up) · [3. Scripts (permalinks at ef58e3d; not changed after it on the branch)](#3-scripts-permalinks-at-ef58e3d-not-changed-after-it-on-the-branch) · [4. The commands, tool, machine and run time](#4-the-commands-tool-machine-and-run-time) · [5. How the pictures and the GIF were made](#5-how-the-pictures-and-the-gif-were-made) · [6. Headline numbers](#6-headline-numbers) · [7. Checks that caught a wrong number or a wrong assumption](#7-checks-that-caught-a-wrong-number-or-a-wrong-assumption) · [8. Failure modes in running it](#8-failure-modes-in-running-it) · [9. What another group needs](#9-what-another-group-needs) · [10. Literature check (2026-12-02)](#10-literature-check-2026-12-02)

How the powder-spreading DEM of the desktop LPBF was set up, run, drawn and checked, from the record of issue #260 and
PR #266. Eleven LIGGGHTS runs of one blade pass, plus a theory script, all in one commit:
[`ef58e3d`](https://github.com/vertical-cloud-lab/digital-alloy-lab/commit/ef58e3d33c1cbd6397e61f58c1b6cf7007d0b713)
(2026-11-20 15:22 UTC). CPU only, one core per case, on a GitHub Actions runner.

## 1. The prompt

From [the prompt](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/266#issuecomment-7030220919)
(2026-11-20 04:15 UTC; full text in `cfd-openfoam.md`), the sentences that asked for it:

> "Run mujocu, powder spreading simulations and theories, run Edison queries to get a second opinion on things, and look up adjacent/related domains, anecdotes, pain points of similar systems, etc. to help with gotchas and such."
>
> "You can spend several hours on this and install what you'd like."

The tracking comment ([7030227187](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/266#issuecomment-7030227187))
then listed "- [x] Tools installed: CalculiX 2.21, LIGGGHTS 3.8 (DEM), Yade, MuJoCo 4.0.1, CadQuery, OpenFOAM (Docker);" [the
rest of that line, about a proxy machine on a campus network, is left out] and "- [ ] *(running)* Powder spreading:
theory and LIGGGHTS DEM". That run died 86 minutes in (section 8); the DEM was committed by the retry, started with
"`@claude` looks like the job quit early. Try again" ([7041092299](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/266#issuecomment-7041092299)).

## 2. How the model was set up

Source: the `dem_spread.py` docstring and
[`powder-spreading.md`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/ef58e3d33c1cbd6397e61f58c1b6cf7007d0b713/desktop-lpbf/powder-spreading.md) §1 and §3.

- **Geometry: a small slice, not the CAD.** Periodic across the blade, 0.4 mm wide (about 7 x D90), 5.8 mm along the
  spread. The blade is a 1.5 mm HSS blade with a full-radius 0.75 mm nose, written as an STL by the script
  (`write_blade_stl`), not exported from the CadQuery model. It moves 3.0 mm at 50 or 150 mm/s
  (`fix move/mesh ... linear`). Blade thickness, gap and dose factor come from the design notes (`budgets.py`,
  `low-profile.md`, `module_params.py`).
- **Substrate:** a flat wall plus 1,292 fixed 30 um spheres standing 10 um proud (35 % cover), in place of the last
  lased layer.
- **Particles:** AlSi10Mg-type, log-normal by volume, D50 36 um, sigma_ln 0.36, sieved 15-63 um, then cut at 20 um
  for the DEM (drops 4.7 % of the mass and 22 % of the particles). Six mass-weighted size bins (22.6-56.4 um), each
  its own atom type, so cohesion is set per size pair. **The PSD is assumed, not measured.** 3,773 / 6,288 / 9,433
  particles at 60 / 100 / 150 um gaps (pile = 1.8 x 0.5 x gap x travel x width, `budgets.py`'s dose factor), inserted
  at 30 % solids with `insert/pack` and settled 2.5 ms at 10 g, then 1.5 ms at 1 g.
- **Contact model:** `pair_style gran model hertz tangential history cohesion sjkr rolling_friction epsd2`
  (Hertz-Mindlin, SJKR cohesion, EPSD2 rolling resistance).
- **Material data:** rho 2680 kg/m3, nu 0.30, restitution 0.60, sliding friction 0.50, rolling friction 0.10, real
  E 75 GPa. Source: the ranges in Girnth et al. 2024 and Ye et al. 2026, collected by the Edison second opinion
  [`followup-powder-spreading/answer.md`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/84e24e41a930ff4d8383164f433bc3b3f7eda9eb/desktop-lpbf/edison/followup-powder-spreading/answer.md)
  (commit `84e24e4`, fetched in the run that died).
- **Softened stiffness:** E_sim = 0.5 MPa, 1.5 x 10^5 times softer than real. Time step 0.2 x the Rayleigh time of
  the smallest particle: 9.0e-7 s, 72k steps for a 50 mm/s pass. The real modulus would need about 2 ns.
- **Cohesion scaled to keep the real pull-off force:** for each type pair, SJKR's k is set so its pull-off equals
  JKR's 1.5 pi Gamma R*: k = (9 Gamma E*^2 / (4 pi^2 R*))^(1/3). Two levels of work of adhesion: Gamma 0.2 and
  1.0 mJ/m2 (Bond number of a D50 particle 13 and 66).
- **The 11 cases:** gap 60 / 100 / 150 um x speed 50 / 150 mm/s x Gamma low / high (10 of the 12), plus one check
  at 10 x the modulus (5 MPa, 60 um, 150 mm/s, low).

## 3. Scripts (permalinks at `ef58e3d`; not changed after it on the branch)

- [`dem_spread.py`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/ef58e3d33c1cbd6397e61f58c1b6cf7007d0b713/desktop-lpbf/analysis/powder/dem_spread.py):
  writes the LIGGGHTS input, blade STL and substrate data for one case, runs it, post-processes it to a JSON.
- [`dem_figures.py`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/ef58e3d33c1cbd6397e61f58c1b6cf7007d0b713/desktop-lpbf/analysis/powder/dem_figures.py): the PNGs and the GIF.
- [`powder_theory.py`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/ef58e3d33c1cbd6397e61f58c1b6cf7007d0b713/desktop-lpbf/analysis/powder/powder_theory.py):
  the hand calculations (Bond numbers, gap passage, blade loads, plate growth, cross-flow pick-up), with DOIs.
- Inputs as run: [`inputs/in.g100_v50_low`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/ef58e3d33c1cbd6397e61f58c1b6cf7007d0b713/desktop-lpbf/analysis/powder/inputs/in.g100_v50_low) and the other ten.

## 4. The commands, tool, machine and run time

From the `dem_spread.py` docstring:

```bash
/tmp/venv/bin/python desktop-lpbf/analysis/powder/dem_spread.py run --gap 60 --speed 50 --coh low
/tmp/venv/bin/python desktop-lpbf/analysis/powder/dem_spread.py run --gap 100 --speed 150 --coh high --E 2.5e6
/tmp/venv/bin/python desktop-lpbf/analysis/powder/dem_spread.py table          # results table (md)
/tmp/venv/bin/python desktop-lpbf/analysis/powder/dem_figures.py               # PNGs and the GIF
```

Each `run` writes `/tmp/powder/<case>/` and calls `/tmp/capmem 3 liggghts -in in.spread -log log.liggghts` with
`OMP_NUM_THREADS=1` (`processors 1 1 1` in the input). The one-step re-run is `dem_baseline` in
[`rerun_all.sh`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/61c286c5f133170b100a91d36a87404ca5798e33/desktop-lpbf/analysis/rerun_all.sh)
(gap 100, 50 mm/s, low cohesion, 3 GB cap).

- **Tool:** LIGGGHTS 3.8 (tracking comment, script docstring), run as the `liggghts` binary. **How it was installed
  is not in the record.** The repo has no install step, and the Actions logs hide the session's tool output
  (`show_full_output: false`). LIGGGHTS warned that this contact-model combination is not on its pre-compiled
  whitelist, so it ran the generic (slower) code path (powder-spreading.md §3).
- **Machine:** a 4-core, 15 GB GitHub Actions runner (rerun_all.sh header), one core per case. No GPU.
- **Run time** (wall clock per case, `wall_s` in each JSON, table in
  [`dem_results.md`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/ef58e3d33c1cbd6397e61f58c1b6cf7007d0b713/desktop-lpbf/analysis/out/powder/dem_results.md)):
  1.0-3.5 min at 150 mm/s (28k steps), 6.0-10.8 min at 50 mm/s (72k steps), 6.8 min for the stiffer check (89k
  steps). About 53 min of single-core time for all 11 (sum of that column). 3,800-9,400 moving particles plus 1,292
  fixed.

## 5. How the pictures and the GIF were made

No OVITO or ParaView. LIGGGHTS writes text dumps (`dump custom ... id type x y z radius vx vy vz`, about 40 frames
over the stroke, plus `final.txt`); `dem_spread.py post` reads them with numpy. `dem_figures.py` then draws with matplotlib (Agg):

- **Side view and GIF:** an 80 um thick slice at mid-width, each particle a circle of its true radius
  (`EllipseCollection`), the blade outline filled grey, the gap as a dashed line. The GIF is 40 such frames
  rendered to RGB, quantised to 64 colours with Pillow, 120 ms a frame, looping:
  [`dem_g100_v50_low.gif`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/ef58e3d33c1cbd6397e61f58c1b6cf7007d0b713/desktop-lpbf/analysis/out/powder/dem_g100_v50_low.gif)
  (100 um gap, 50 mm/s, Gamma 0.2).
- **Top views:** height maps of the measured zone, grey where the substrate is bare (`dem_topview.png`).
- **Summary:** packing, coverage and holes against the gap, the stiffer check as a hollow marker:
  [`dem_summary.png`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/ef58e3d33c1cbd6397e61f58c1b6cf7007d0b713/desktop-lpbf/analysis/out/powder/dem_summary.png).

## 6. Headline numbers

From powder-spreading.md (short answer and §3) and `dem_results.md`, measured over x 1.85-3.55 mm, the steady part
of the stroke:

- **Gap, Gamma 0.2:** 60 um (about D90) covered 46-51 % of the plate with 4-8 % in holes wider than D50; 100 um
  (1.75 x D90) covered 70-77 % with under 1 % holes; 150 um covered 88 % with none.
- **Cohesion beats speed:** Gamma 0.2 to 1.0 halved the packing (0.24 to 0.11) and left 10-34 % of the plate in holes
  at every gap and speed tried. 50 instead of 150 mm/s gave +10-18 % packing for the drier powder.
- **Segregation:** the layer is finer than the feed (over 43 um: 16-25 % against 28 %), so the overflow comes out
  coarse; sieve it before reuse.
- **Blade load:** drag 8-45 mN and lift 8-170 mN per metre of blade, so 3 mN or less on the 70 mm blade.
- **Dose:** at low cohesion the blade lays 12, 23 and 35 um of solid at 60, 100 and 150 um gaps, against the 27 um a
  layer `budgets.py` doses.
- **From the theory script, not the DEM:** the 200 C plate stack grows 112 um against a cold zero (plate 42, heater
  block 62, standoffs 7 um; `theory.md`).
- **Settings it recommends** (to confirm on a test rig): zero the gap hot; first 3-5 layers at 2 x D90 + Rz (120 um)
  on a sacrificial base; spread at 50 mm/s (25 for a new powder); dose by the gap.

## 7. Checks that caught a wrong number or a wrong assumption

1. **The FEA's 10 N spreading load case was about 1000 x the spreading load.** The DEM put the blade load in
   millinewtons, so 10 N was re-read as a jam load: a coarse particle wedged against the part gives
   0.3-1.3 N *(calc)*. So the risk is streaks, not deflection (powder-spreading.md short answer; retry comment
   [7041099336](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/266#issuecomment-7041099336)).
2. **A cold-zeroed gap would strike.** The recipe gap was 0.05 mm blade to plate, zeroed cold; the theory script found
   the plate top rises about 112 um at 200 C. Fix: zero the gap hot, and log the drift (powder-spreading.md §5 item 1).
3. **The dose was short for first layers.** `budgets.py` doses 27 um a layer; spreads at 100-150 um gaps lay 23-35
   um. Fix: dose by the gap, about 2.5-3 for the first layers, then 1.8 (§5 item 3).
4. **The softened contacts were checked, and bounded the result.** A 10 x stiffer run raised packing from 0.169 to
   0.195 and coverage from 0.46 to 0.51. So the DEM's packing and coverage are lower bounds and the high-cohesion
   case is pessimistic. Its packing (0.17-0.24) is under half the powder's apparent density (0.52, Kraner 2020 via
   Edison), stated as a limit rather than hidden (§3, §4).
5. **The time step was checked by LIGGGHTS itself.** `fix check/timestep/gran` gave only "dt is 20.000009 % of
   Rayleigh" warnings; each JSON stores `dt_over_rayleigh`, the 99th-percentile overlap (0.5-3.1 %) and contacts over
   5 % (only at the 60 um gap: the jam).
6. **D90 was quoted two ways.** The DEM tables use 57 um (before the 63 um sieve cut); after the cut D90 is 52 um, so
   the gap/D90 ratios are 10 % higher. powder-spreading.md §1 states this rather than silently mixing them.
7. **The steady layer is thicker than assumed.** The notes had 60 um as the steady layer for 30 um steps at 50 %
   packing; Lu 2026 and Bidare 2017 put it at dz / packing, 75-150 um (§4).
8. **Re-runs reproduced it.** The full re-run on the final model on 2026-11-20/21 reported "CFD, DEM | identical to
   the committed results"
   ([7051629464](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/266#issuecomment-7051629464)).

## 8. Failure modes in running it

- **The first run quit early.** Run [44673179904](https://github.com/vertical-cloud-lab/digital-alloy-lab/actions/runs/44673179904)
  had the DEM running alongside OpenFOAM, MuJoCo and CAD sweeps. Its log ends at 05:42:03 UTC with exit code 143 and
  `The runner has received a shutdown signal`, 86 minutes in, no timeout. The retry's diagnosis
  ([7041099336](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/266#issuecomment-7041099336)):
  "It had OpenFOAM, the DEM, MuJoCo and several CAD sweeps running at once on 4 cores and 15 GB, so it most likely ran out of memory. This run capped every simulation's memory; it peaked at 8.2 GB and never touched swap."
  The log hides tool output, so out-of-memory is inferred, not shown. Nothing from the DEM was committed before the
  runner died; the retry ([44747064389](https://github.com/vertical-cloud-lab/digital-alloy-lab/actions/runs/44747064389))
  committed it.
- **The fix:** every LIGGGHTS call wrapped as `/tmp/capmem 3 liggghts ...` with `OMP_NUM_THREADS=1`. `capmem` is a
  wrapper written inside the sessions (a `systemd-run --user --scope -p MemoryMax=...` one-liner); its text is in
  [tools-and-versions.md](tools-and-versions.md#memory-caps-what-kept-the-runner-alive).
- **Slow path:** the contact-model combination is off LIGGGHTS' pre-compiled whitelist, so it runs the generic code.
  Budget the time above, not a faster figure.
- **Statistics are thin.** One random seed per case and a 0.4 mm wide domain: holes wider than about 0.4 mm cannot
  form, and differences under about 0.02 in packing are noise (§6).

## 9. What another group needs

- LIGGGHTS 3.8 as a `liggghts` binary. The record does not say how it was installed. Ubuntu's universe archive has
  `liggghts` 3.8.0+repack1 (seen with `apt-cache policy liggghts` on a 26.04 runner, 2026-12-02), which matches the
  version and binary name: `sudo apt-get install -y liggghts` is the likely route, **untested** here.
- Python 3.12 with numpy, scipy, matplotlib and Pillow
  ([`requirements.txt`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/61c286c5f133170b100a91d36a87404ca5798e33/desktop-lpbf/analysis/requirements.txt)).
  No CadQuery: the blade and substrate are written by the script.
- One core and up to 3 GB per case; 1-11 min per case at 4,000-9,400 particles; about an hour of single-core time for
  a 2 x 3 x 2 sweep. No GPU.
- Your own inputs: blade nose radius, gap, speed and dose factor from your design; a PSD (ideally measured);
  contact parameters from a calibration paper for your alloy. The two Gamma levels here bracket theory and published
  AlSi10Mg calibrations; they are not calibrated to any real powder.
- Before trusting it: a stiffness check (here 10 x), a second seed, and the test-rig weighings in powder-spreading.md
  §5 (deposit per pass at several gaps and speeds, cold and at 200 C). Nothing here has been checked on hardware.

## 10. Literature check (2026-12-02)

From Edison's `lpbf_design_checks` answer ([`edison-trajectories/skills-pr312-check/`](https://github.com/vertical-cloud-lab/digital-alloy-lab/tree/claude/issue-310-20261202-0409/edison-trajectories/skills-pr312-check)) and a manual search on 2026-12-02. Every DOI below was checked against Crossref.

- **A 0.4 mm periodic slice is standard practice.** Published spreading DEM uses slices 0.3–0.5 mm wide: 4 × 0.3 mm
  (Marchais et al. 2021, [10.1007/s40571-020-00380-z](https://doi.org/10.1007/s40571-020-00380-z)) and 4 × 0.5 mm
  (Habiba and Hebert 2023, [10.3390/ma16072824](https://doi.org/10.3390/ma16072824)).
- **One measured spreading force exists, and it's higher than the DEM's.** Brika and Brailovski 2023
  ([10.3390/jmmp7040135](https://doi.org/10.3390/jmmp7040135)) measured 0.006–0.041 N per cm of blade, with
  Ti-6Al-4V powder (D50 36 µm), 30–100 µm layers and 100–500 mm/s.
  - On a 70 mm blade that's about 0.04–0.3 N: 35–240× below 10 N rather than ~1000×, and roughly 15–100× above this
    DEM's 3 mN or less.
  - Edison found no published force, and no AlSi10Mg data turned up.
  - Reading 10 N as a jam load still holds. The DEM's absolute force may be low, so check it against a measurement
    before using it for anything but the comparison with 10 N.
