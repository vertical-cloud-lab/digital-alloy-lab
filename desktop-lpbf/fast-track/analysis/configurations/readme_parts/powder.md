## 5. Powder: hopper dose and layer quality

Scripts: `powder_table.py`, `powder_plots.py`. Data: [`powder/`](powder/). Status: `from repo` and `hand calculation`;
**no new DEM run was finished.**

**What was computed.** Nothing new was simulated. The table collects PR 355's DEM results (hopper discharge and blade
spreading, LAMMPS) for each bed, and scales them by hand to the cases PR 355 did not run: 316L, and the strokes and
layers a build needs.

**What it shows.**

- **The three-bar bed's hopper doses about right, and the Ø40 bed's hopper does not.** With the vibrator braked
  0.15 s after it starts, the three-bar hopper (1.5 mm slit) drops 0.60 g a stroke, 2.0 times a 40 µm layer, and a
  full hopper lasts 292 strokes. The Ø40 hopper (3.0 mm slot) keeps running after the brake: 6.0 g a stroke, 90 times
  a layer, so a full hopper lasts 7 strokes and the overflow fills in 3 layers. A build on the Ø40 bed needs 250 to
  333 layers. The Ø40 hopper needs a slot near 1.5 mm or a shutter before it can run a build
  (`powder_what_changes`).
- **The three-bar build nearly empties its hopper.** It needs 164 g of AlSi10Mg, 94 % of the hopper's 175 g, and 367
  layers at 30 µm against 292 strokes a full hopper. One refill, or a larger hopper, is part of that build.
- **The spread layer is thin and patchy in the model:** packing 0.22 and 44 % coverage for a 40 µm gap with the cord
  held still, and worse (0.12, 26 %) if the vibrator shakes the cord all stroke. The first few layers build up to a
  full layer; this is the DEM's single-layer result, not a steady state.
- **316L was not simulated.** By density the dose per stroke is 2.9 times heavier (22.6 g against 7.7 g as drawn on
  the three-bar hopper) for the same sheet thickness, and the powder is less cohesive for its weight (Bond number 21
  against 63), so it should flow more freely and may not arch at the 1.5 mm slit the way AlSi10Mg does.

![Powder load and dose by bed](plots/powder-load-and-dose-by-bed.png)

**Seeds and particles.** PR 355's fixed seeds, unchanged (hopper: diameters 21, packing 4, refill 1000 plus the chunk
number, refill diameters 91; spread: diameters 17, packing 8, floor bumps 1). The hopper run is a 1 mm slice with
about 1,900 coarse grains (grain scale 6), topped up as it drains; the spread strip has about 12,900 grains at real
size. Solver: LAMMPS 20251210, JKR contact with rolling and twisting resistance, one core.

**Limits.**

- Coarse grains and softened contacts: read the absolute numbers as estimates, and the mechanisms and trends as the
  result. PR 355 checked two things: grain scale 6 against 4 changes the discharge rate by 2 % and the sheet's mass
  by 8 %, and a contact modulus of 5 MPa against 1 MPa leaves the layer's coverage at 44 %.
- The lot and the day's humidity move the dose by up to a factor of two (23 to 40 mg/mm/s across the lots tried).
- `FT-0` has no hopper to simulate: a hand-pushed bar is not the DEM's steady 40 mm/s blade.
- `PR266`'s roller dose is not modeled, because the roller's flutes are not drawn.
- The 316L DEM re-run (`powder_rerun_dem.py`) was started by the first run and not saved.
