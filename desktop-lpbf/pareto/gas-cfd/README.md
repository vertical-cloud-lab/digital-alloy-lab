# Pareto study: argon over the bed with bought or outsourced nozzles (OpenFOAM)

For [issue #389](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/389), run 2026-12-12 from 06:47 UTC,
from the planning run on PR #294. `options.csv` (rows with `area = gas`) follows the shared results format of the
Pareto runs. **Work in progress: the answer section is filled in as the studies finish.**

## Answer

(to come)

## The bought and outsourced hardware

From [`vendor/vendor_reads.csv`](vendor/vendor_reads.csv) (live reads, 2026-12-12 07:04–07:23 UTC) unless a row says
otherwise:

- **Air knives.** EXAIR's 6 in. Super Air Knife lists at $322 (aluminum, 110006), $589 (303 stainless, 110006SS)
  and $869 (316, 110006SS-316; $829 at Global Industrial, ships in 3 business days). Aluminum with plastic shims is
  rated to 180 °F, stainless with stainless shims to 800 °F, so only the stainless ones can sit by the 200 °C plate.
  EXAIR's data start at 20 psig (187 L/min for 6 in.); at 25 L/min the 0.002 in. gap passes argon at about
  50 m/s.
- **Flat-fan nozzles.** Loc-Line's 1/4 in. flat nozzles are $8.15 for four and a modular manifold kit $17.17, but
  acetal is rated to 170 °F. The stainless flat-fan nozzles (Spraying Systems WindJet AA727-SS, Lechler
  600.130.1Y) publish flows but no prices; EXAIR's 316 flat nozzles are $133 (1 in.) and $173 (2 in.).
- **Perforated sheet and cloth.** McMaster's perforated 304 shows specs but no price to a non-browser read; TWP's
  100-mesh 304 cloth starts at $10. SendCutSend and OSH Cut both cut 0.4–0.8 mm holes in 0.030–0.060 in. 304 from
  an instant quote (a file is needed; none was uploaded).
- **Porous sintered metal.** Reichelt Chemietechnik's 125 × 125 × 3 mm 316L plates (13, 20 or 32 µm) are EUR 251
  net; Mott's rolled sheet is quote-only, but its data sheet gives the pressure-drop law used here.
- **Tube.** 3/8 in. × 0.035 in. 316 seamless, 6 ft, $29.85 (U.S. Plastic).
- **Welding trailing shields** (Arc-Zone: CK, Argweld) are $550–1,025 and blow down onto a weld, not across a
  plate; not modelled.

## The sweep and the surrogate

The sweep ([`sweep.py`](sweep.py), every point in [`out/sweep_T3.csv`](out/sweep_T3.csv)) varied an even slot over
the T3 bed in nine variables: the exit's height *h* (3–12 mm), its floor's height over the bed *z0* (0–6 mm), its
angle down to the bed (0–15°), its gap to the plate (5–30 mm), the argon flow (25–100 L/min per 120 mm of width), the
exit's turbulence (2–10 %), and the collector's opening (top 6–16 mm, bottom 0–3 mm, gap behind the plate 3–20 mm).
Each point is a 2D centre-plane case on the medium mesh (6,000–12,000 cells, 30–80 s of solver time on one core). It scored
each point by

    min(slowest 3 mm speed over the plate, 2.7) / 2.5 − 5 × max(0, peak shear − 0.094) / 0.094 − 2 × (1 − fume caught) − 0.1 × flow / 100 L/min

so that a sheet at 2.5 m/s everywhere scores 1, the peak shear is held under 0.094 Pa (the shear at which the
optimizer run's shear score starts to fall), all the fume must be caught, and argon is cheap.

- **48 scrambled Sobol points** (seed 389). The best, `s007`, was a 4.1 mm exit almost on the bed, angled 13° down,
  30 mm before the plate, 88 L/min: 71 % of the plate at 2.5 m/s, 0.091 Pa, all fume caught.
- **16 SAASBO points** (four rounds of four, BoTorch's fully Bayesian SAAS GP with NUTS and qLogNEI). None beat
  `s007`: with 48 points in nine variables, the acquisition went to the box's corners (a thin, slow sheet at 25 L/min
  scores well on shear and fume), and the best, `b006`, scored 0.67.
- **12 targeted points** built from what the surrogates' lengthscales said mattered (the exit's height and the flow
  for the sheet; those two, the exit's height over the bed and the gap for the shear; the collector's opening for
  the fume). The best, **`t001`: a 5.3 mm exit with its floor on the bed, no angle, 15 mm before the plate,
  100 L/min: 82 % of the plate at 2.5 m/s, 0.071 Pa, all fume caught.** It is the only point of the 76 with a
  sheet over 80 %, a peak under 0.094 Pa and over 95 % of the fume. Its neighbours show the trade: the same slot
  7 mm before the plate gives 96 % and 0.115 Pa (`t002`), 25 mm before gives 57 % and 0.057 Pa (`t000`). Lifted 1–2 mm off the bed, 7 mm before the
  plate, a 4–5 mm slot at 74–95 L/min puts at most 34 % of the plate at 2.5 m/s in 2D (`t006`–`t009`): the share
  is a steep function of the flow when the mean speed is near 2.5 m/s.

![Peak plate shear against the share of the plate at 2.5 m/s or more, for the 76 sweep points](out/fig_sweep_T3.png)

*The 76 2D sweep points: peak shear on the plate against the share of the plate with a 3 mm speed of 2.5 m/s or
more. Lines: 0.094 Pa (the optimizer's full shear score) and 0.118 Pa (the top of the 63 µm pick-up band).*

**The surrogate.** One SAAS GP per metric (the objective, the share at 2.5 m/s, the mean 3 mm speed, the peak and
99th-percentile shear on log scales, the fume caught, the exit's total pressure on a log scale) fitted on all 76
points and saved in [`out/surrogate/T3/`](out/surrogate/T3/): `<metric>.pt` holds the GP's state with its MCMC
samples and the training data, `train.csv` the data, `summary.json` each GP's median lengthscales and fit. Load
one with [`surrogate.py`](surrogate.py):

    python surrogate.py T3 tau_max_Pa h=5.3 z0=0 theta=0 gap=15 lpm=100 tu=0.02 col_z1=10.6 col_gap=11 col_z0=0.6
    # -> 0.0718 +/- 0.0032 Pa (t001's own run: 0.0705)

- The fits at the training points are tight for the mean speed, the shear, the fume and the pressure (root-mean-square
  error 0.02 m/s, 1.5 % in log shear, 0.1 point of fume), but **the share at 2.5 m/s is rough** (0.11 against a spread of
  0.28): it is a step-like function of the slowest speed over the plate, so read it from the mean and the slowest
  speed instead.
- In 2D the plate is a line of about 100 cells, so the 99th-percentile shear equals the peak and its GP repeats the
  peak's.
- These are fits to 2D centre-plane cases. The 3D cases read the peak shear 12–15 % higher than 2D at the sweep's
  best (the slot's ends), so use the GPs to rank designs and run the pick in 3D, as `cases.py` does.

## What was run

- **One parametric OpenFOAM v2406 case for every nozzle family** ([`gcfd.py`](gcfd.py)). A structured blockMesh of
  the argon over the powder plane, half the chamber with a symmetry plane on the bed's centre line. The nozzle and
  collector bodies are cut out of the mesh. The nozzle's exit is a set of inlet patches (a slot, possibly with the
  repo's measured exit profile; a row of round or flat-fan jets; an air knife as a 0.6 mm slot with the knife's
  momentum). The collector's opening draws the same flow evenly. The solver set-up is the repo's
  ([`make_case.py`](../../fast-track/analysis/cfd/make_case.py)): steady `simpleFoam`, k-ω SST, argon at 1.65 kg/m³ and 22.6 µPa s, the first cell
  at y+ < 1 on the bed, except under the air knife's 50 m/s jet (y+ 1.7–2.7) and at the sweep's best's flush exit on its
  coarse mesh (1.3). Chamber: FT-1's Saginaw box (398 × 296 mm inside, 148 mm over the powder plane).
- **The same metrics as the repo's gas runs** ([`gpost.py`](gpost.py)): the horizontal speed 1, 3 and 5 mm over
  the plate on a 0.5 mm grid and its share at 2.5 m/s or more; the wall shear on the bed against the 0.053–0.118 Pa
  pick-up band of 63 µm AlSi10Mg (the thresholds in [`ft1t3.json`](../../fast-track/analysis/out/cfd/ft1t3.json)), on the plate, on the
  bars and on the deck between the exit and the plate (from 2 mm past the exit: an exit flush with the deck starts
  the deck's boundary layer at the exit line in the model, where its shear grows without bound as the mesh is
  refined, whereas a real nozzle's floor has grown one already); massless fume tracers from 0.5–3 mm over the
  build area, caught by the collector or not; spatter (the launch set and drag physics of
  [`gas_spatter.py`](../../fast-track/analysis/configurations/gas_spatter.py): 10–150 µm AlSi10Mg and 316L droplets at 1–10 m/s, seed 20261211, 18,000
  launches), counted when it lands back on the build area.
- **Three meshes for every reported case** ([`study.py`](study.py), [`cases.py`](cases.py)): mesh factors 1.4,
  1.0 and 0.71 (coarse, medium, fine; the fine has about 2.6 times the medium's cells), each finer mesh started
  from the coarser one's solution, every field averaged over its last 150–500 iterations. The grid convergence index
  (Celik et al. 2008, [`gci.py`](gci.py)) is given where the three values converge monotonically, with the last
  change smaller than the one before and an observed order of 0.5–6. Oberkampf & Roy's more conservative GCI
  (safety factor 3) is given next to it. Otherwise the three values are shown as a band. The 2D knife uses
  h = N^(-1/2).
- **A design sweep of the even slot** ([`sweep.py`](sweep.py)): 48 scrambled-Sobol points, then SAASBO rounds
  (BoTorch's `SaasFullyBayesianSingleTaskGP`, NUTS, `qLogNoisyExpectedImprovement`), over the exit's height, its
  height over the bed, its angle, its gap to the plate, the argon flow, the exit's turbulence and the collector's
  opening. Each point is a 2D centre-plane case on the medium mesh. The surrogates (one SAAS GP per metric) are
  saved in [`out/surrogate/`](out/surrogate/) with a loader, [`surrogate.py`](surrogate.py).
- **Prices and lead times** from live reads on 2026-12-12 ([`vendor/vendor_reads.csv`](vendor/vendor_reads.csv),
  83 rows, 66 read live, notes in [`vendor/NOTES.md`](vendor/NOTES.md)), the sibling run's quotes
  (`claude/pareto-outsourced-parts-20261212`) and the repo's printed-part quotes (`printed/quotes/summary.csv`).
  No logins, carts or contact with vendors.

## Limits

- **A reduced geometry.** The bed is a flat wall at the powder plane; the nozzle and collector are boxes with the
  exit and the opening cut in; the chamber is an empty box (FT-1's Saginaw box unless a case says otherwise). The
  scan head's tube, the window, the recoater and the hopper are left out. Against the repo's full-CAD run of the
  current nozzle with fix 2 ([`ft1t3.md`](../../fast-track/analysis/out/cfd/ft1t3.md)), the reduced model with that
  nozzle's measured exit profile (`REF_T3`) reads:
  - the sheet 8–9 % slower: 2.60–2.65 against 2.85–2.88 m/s 3 mm up, so 67–75 % of the plate is at 2.5 m/s against 80–90 %;
  - the fume caught 6–14 points higher: 98–99 % against 84–93 %, since the empty box has nothing to break up the return flow;
  - the spatter back on the bars within a point: 4.9–5.6 % against 5.7–5.9 % for AlSi10Mg;
  - the plate's peak shear a little lower: 0.128–0.140 against 0.145–0.155 Pa.

  Compare the designs with each other in this model, not with the repo's full-CAD numbers.
- **The nozzle's inside is not modelled.** Each family's exit is a boundary condition: an even slot (what a
  perforated, mesh or porous face, or a printed straightener, is there to make), the repo's measured fix-2 profile
  for the current nozzle, square holes of the drilled holes' area, flat-fan orifices of an assumed 6 × 1.5 mm, or a
  knife's momentum through a 0.6 mm slot. Whether a given straightener really gives an even exit is a bench check
  (as `ft1t3.md` asks of the screen pack).
- **Hole rows and flat fans are one pitch of an endless row** (symmetry planes each side of a jet), so their
  numbers leave out the row's ends; the knife is the 2D centre plane. Both are cheaper models than the 3D slot
  cases; the slot cases show what the ends add (the peak shear at the plate's side margin).
- **The sweep is 2D.** On the even 120 × 4 slot, the 2D twin ([`out/cases/U120_T3_2d.json`](out/cases/U120_T3_2d.json))
  reads:
  - the mean sheet 2–3 % under 3D (2.58 against 2.62–2.65 m/s);
  - the peak shear within 3 % of the 3D peak over the bars (0.108 against 0.104–0.106 Pa);
  - a share at 2.5 m/s of 63 % against 73–79 %.

  The 2D model also cannot see the slot's end vortex, which sets the 3D peak on the plate's side margin. Use the
  sweep to rank designs, then run the pick in 3D.
- **Steady RANS (k-ω SST)** with fields averaged over the last iterations: unsteady shedding at the slot's ends or
  behind the collector's lip is averaged out, so a peak shear may flicker above its mean.
- **Prices:** live list prices and instant quotes, not checkout totals, with Provo's 7.45 % tax added. Parts that
  need a new drawing (a redrawn DMLS nozzle, a laser-cut stack for the T3) are priced from the nearest quoted part
  and marked `estimate` in their row. EUR prices use 1.10 USD/EUR.
- **Pressure drops** of screens, perforated plates and porous media are correlations (Armour & Cannon, Idelchik,
  Mott's data-sheet law), not measurements.

## Files

| File | What it is |
|---|---|
| [`options.csv`](options.csv) | the gas rows in the shared format (`python options.py` rebuilds it from the studies) |
| [`out/report.md`](out/report.md) | every table here, generated (`python report.py`) |
| [`out/studies/`](out/studies/) | one JSON per three-mesh study: each mesh's metrics, residuals, y+, and the GCI |
| [`out/cases/`](out/cases/) | one JSON per OpenFOAM case (sweep points `sw_*`, screens `kn2d_*`, `jc_*`, `fc_*`, study meshes `<study>_<mesh>`) with its full spec |
| [`out/sweep_T3.csv`](out/sweep_T3.csv) | every sweep point with its design and metrics, best first |
| [`out/surrogate/T3/`](out/surrogate/T3/) | the saved SAAS GPs (`<metric>.pt`), their training data (`train.csv`) and lengthscales (`summary.json`) |
| [`out/fig_sweep_T3.png`](out/fig_sweep_T3.png), [`out/fig_mesh.png`](out/fig_mesh.png) | the two figures |
| [`vendor/`](vendor/) | the live vendor reads and their notes |
| [`gcfd.py`](gcfd.py), [`grun.sh`](grun.sh), [`gpost.py`](gpost.py) | case writer, runner (Docker `opencfd/openfoam-run:2406`), post-processing |
| [`families.py`](families.py) | the nozzle families, the plates and the pressure-drop models |
| [`cases.py`](cases.py), [`study.py`](study.py), [`gci.py`](gci.py) | the reported cases and their three-mesh studies |
| [`sweep.py`](sweep.py), [`surrogate.py`](surrogate.py) | Sobol + SAASBO sweep and the surrogate loader |
| [`batch.py`](batch.py), [`figures.py`](figures.py), [`report.py`](report.py), [`options.py`](options.py) | helpers |

To re-run a study: `python cases.py run OPT_T3` (Docker, 2 cores, about 45 minutes on this runner).
