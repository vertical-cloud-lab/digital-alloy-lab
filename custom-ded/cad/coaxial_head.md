# CuDED-1 coaxial head: high-fidelity reconstruction (CAD fidelity 2 of 6, issue 516)

Work in progress on branch `claude/custom-ded-cad-coaxial-head`. This file will hold the sources, grades,
derived geometry and check results for the coaxial head subsystem of CuDED-1 (`model.py`): QBH collimator,
focus module, protective-window cartridge, 4-jet nozzle with its water, gas and powder ports, the 3-6 degree
tilt mount, the Z bellows and the head clamp.

Plan (2026-12-17):

1. Find the best source for each part (maker's STEP, then a dimensioned drawing, then seller photos scaled
   from a known dimension). Vendor files are not committed: their URL and sha256 are listed here.
2. Draw each part from its source in `coaxial_head.py`, and swap it into `model.py` in every build state.
3. Re-run `checks.py` (clashes, motion sweeps, standoff and powder focus, bend radii, glove reach) and fix what
   the real geometry breaks.
4. Grade every part in `FIDELITY.md`; record part number, price and lead-time changes in `design/bom.csv`.
