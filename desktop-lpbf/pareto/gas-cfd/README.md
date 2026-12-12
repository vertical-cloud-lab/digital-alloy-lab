# Pareto study: argon over the bed with bought or outsourced nozzles (OpenFOAM)

For [issue #389](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/389), started 2026-12-12 06:47 UTC
from the planning run on PR #294. **Work in progress: this file is replaced by the answer as the run goes.**
`options.csv` (rows with `area = gas`) follows the shared results format of the Pareto runs.

## What is being run

- `gcfd.py`: one parametric OpenFOAM case for every nozzle family: a structured blockMesh of the gas over the powder
  plane with the nozzle and collector bodies cut out, the exit as inlet patches (a slot, a porous face, a row of
  jets, an air knife's momentum-equivalent slot) and an even-draw collector. The repo's solver set-up
  (`analysis/cfd/make_case.py`: simpleFoam, k-ω SST, argon 1.65 kg/m³, 22.6 µPa s), with the first cell at y+ < 1.
- `gpost.py`: the sheet 1, 3 and 5 mm over the plate, the shear on the powder against the 0.053–0.118 Pa pick-up
  band, fume tracers to the collector, and spatter (the launch set and physics of
  `analysis/configurations/gas_spatter.py`, seed 20261211).
- `sweep.py`: Sobol batch, then SAASBO rounds, over an even slot's height, height over the bed, angle, gap, flow,
  turbulence and the collector's opening (2D screening model); `study.py`: three meshes and a GCI for every
  reported case (3D, half the chamber).
