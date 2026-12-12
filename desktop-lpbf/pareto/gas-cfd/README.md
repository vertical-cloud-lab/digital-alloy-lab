# Pareto study: argon over the bed with bought or outsourced nozzles (OpenFOAM)

For [issue #389](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/389), run 2026-12-12 from 06:47 UTC,
from the planning run on PR #294. `options.csv` (rows with `area = gas`) follows the shared results format of the
Pareto runs. **Work in progress: the answer section is filled in as the studies finish.**

## Answer

(to come)

## What was run

- **One parametric OpenFOAM v2406 case for every nozzle family** ([`gcfd.py`](gcfd.py)). A structured blockMesh of
  the argon over the powder plane, half the chamber with a symmetry plane on the bed's centre line. The nozzle and
  collector bodies are cut out of the mesh. The nozzle's exit is a set of inlet patches (a slot, possibly with the
  repo's measured exit profile; a row of round or flat-fan jets; an air knife as a 0.6 mm slot with the knife's
  momentum). The collector's opening draws the same flow evenly. The solver set-up is the repo's
  (`analysis/cfd/make_case.py`): steady `simpleFoam`, k-ω SST, argon at 1.65 kg/m³ and 22.6 µPa s, the first cell
  at y+ < 1 on the bed. Chamber: FT-1's Saginaw box (398 × 296 mm inside, 148 mm over the powder plane).
- **The same metrics as the repo's gas runs** ([`gpost.py`](gpost.py)): the horizontal speed 1, 3 and 5 mm over
  the plate on a 0.5 mm grid and its share at 2.5 m/s or more; the wall shear on the bed against the 0.053–0.118 Pa
  pick-up band of 63 µm AlSi10Mg (the repo's `ft1t3.json` thresholds); massless fume tracers from 0.5–3 mm over the
  build area, caught by the collector or not; spatter (the launch set and drag physics of
  `analysis/configurations/gas_spatter.py`: 10–150 µm AlSi10Mg and 316L droplets at 1–10 m/s, seed 20261211, 18,000
  launches), counted when it lands back on the build area.
- **Three meshes for every reported case** ([`study.py`](study.py), [`cases.py`](cases.py)): mesh factors 1.4,
  1.0 and 0.71 (coarse, medium, fine; the fine has about 2.6 times the medium's cells), each finer mesh started
  from the coarser one's solution, every field averaged over its last 150–250 iterations. The grid convergence index
  (Celik et al. 2008, [`gci.py`](gci.py)) is given where the three values converge monotonically; otherwise the
  three values are shown as a band.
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

(to come)
