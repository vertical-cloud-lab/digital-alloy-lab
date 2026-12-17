## 5. Powder: hopper dose and layer quality

Scripts: `powder_table.py`, `powder_plots.py`, and `powder_slit_dem.py` (issue 413). Data: [`powder/`](powder/).
Status: `from repo` and `hand calculation`, and `simulated` for the Ø40 hopper's re-cut slit (issue 413's DEM runs, in
[`powder/dem/`](powder/dem/)).

**What was computed.** The table collects PR 355's DEM results (hopper discharge and blade spreading, LAMMPS) for each
bed, and scales them by hand to the cases PR 355 did not run: 316L, and the strokes and layers a build needs. Issue 413
ran PR 355's hopper slice again on the Ø40 hopper re-cut to a 1.5 mm slit with its lips 1.0 mm up. Each run follows the
parked sequence the control now runs: a 0.11 s pulse at the park, the brake, 0.24 s for the heap to choke the slit,
then the stroke with the vibrator off. There is one run each for 316L and three AlSi10Mg lots (the base lot, and lots
with every diameter × 0.8 and × 1.25), and one more for 316L with no pulse at all.

**What it shows.**

- **Re-cut to the three-bar hopper's 1.5 mm slit and dosed parked, the Ø40 bed's hopper doses AlSi10Mg about
  right** (issue 413). Its old 3.0 mm slot kept running after the brake: 6.0 g a stroke, 90 times a 40 µm layer, so a
  full hopper lasted 7 strokes and the overflow filled in 3 layers (PR 355). At the re-cut slit the heap under it
  chokes it after the brake for all three AlSi10Mg lots. For the base and fine lots the stroke drags out a little more
  (0.07 and 0.22 of a layer) before it chokes again, and they dose 2.0 and 2.2 layers' worth a stroke at 30 µm (0.101
  and 0.110 g). The coarse lot was still running when its run ended; carried at the run's last rate over the rest of
  the stroke, an upper estimate, it doses 7.9 layers' worth (0.40 g). At the base lot's dose a full hopper lasts about
  550 strokes, so a 250–500-layer build needs no refill: issue 492 ran MK-08's walls up to 60 mm, and filled to 5 mm
  under the rim it holds ~59 g (as drawn before, ~31 g lasted about 270 strokes, `process/out/powder_budget.md`). A
  15 mm first-coupon build sends about 18 g to the overflow, whose slot and cup hold 25 g. The three-bar hopper's slit, braked 0.15 s after the vibrator starts with the hopper moving,
  drops 0.60 g a stroke, 2.0 times a 40 µm layer, and a full hopper lasts 292 strokes.
- **The three-bar build nearly empties its hopper.** It needs 164 g of AlSi10Mg, 94 % of the hopper's 175 g, and 367
  layers at 30 µm against 292 strokes a full hopper. One refill, or a larger hopper, is part of that build.
- **Powder per build on the Ø40 (issue 492):** a 15 mm build doses 50 g and a 10 mm build 33 g, at the 2 layers' worth
  a stroke (0.100 g) that the bench calibration sets each lot's pulse to (`commission.dose_calibration`). The 45 g
  quoted earlier was `fast_track.py`'s 1.8× dose factor, which the control doesn't use. Each lot is dried 2 h at
  ~200 °C under vacuum, in a cycle started the evening before (the cool-down under vacuum takes the night), and
  weighed out in the glovebox (fast-track README §3.3).
- **The spread layer is thin and patchy in the model:** packing 0.22 and 44 % coverage for a 40 µm gap with the cord
  held still, and worse (0.12, 26 %) if the vibrator shakes the cord all stroke. The first few layers build up to a
  full layer; this is the DEM's single-layer result, not a steady state.
- **316L runs free through the re-cut slit** (issue 413). It is less cohesive for its weight (Bond number 21 against
  AlSi10Mg's 63), and with the vibrator off it pours until its own heap chokes the slit; the stroke then drags out
  more. With no pulse at all a stroke lets out «NP_LAYERS» layers' worth of 316L at 30 µm («NP_G» g), and at the
  AlSi10Mg lot's 0.11 s pulse «SS_LAYERS». So the pulse can't set its dose, and at that dose the overflow slot fills in
  «SS_OVERFLOW» layers of a 250–333-layer build. A 316L build on the Ø40 needs the backup shutter (parts.csv M3s) or a
  narrower slit; neither is simulated. On the three-bar hopper as drawn (vibrator on all stroke), 316L's dose by
  density is 2.9 times AlSi10Mg's (22.6 g against 7.7 g a stroke), a hand scaling.

![Powder load and dose by bed](plots/powder-load-and-dose-by-bed.png)

![The Ø40 hopper's dose, parked, by lot](plots/powder-parked-dose.png)

**Seeds and particles.** PR 355's fixed seeds, unchanged (hopper: diameters 21, packing 4, refill 1000 plus the chunk
number, refill diameters 91; spread: diameters 17, packing 8, floor bumps 1). The hopper run is a 1 mm slice with
about 1,900 coarse grains (grain scale 6), topped up as it drains; the spread strip has about 12,900 grains at real
size. Solver: LAMMPS 20251210, JKR contact with rolling and twisting resistance, one core. Issue 413's runs keep these
seeds and the slice's coarse grains (l = 6 for the base lot and 316L, 6 / s for the lot with diameters × s, so the
grains are the base run's size and what changes is the cohesion for their size), about 5,900 grains to start, «WALL»
each on one core.

**Limits.**

- Coarse grains and softened contacts: read the absolute numbers as estimates, and the mechanisms and trends as the
  result. PR 355 checked two things: grain scale 6 against 4 changes the discharge rate by 2 % and the sheet's mass
  by 8 %, and a contact modulus of 5 MPa against 1 MPa leaves the layer's coverage at 44 %.
- The lot and the day's humidity move the dose by up to a factor of two (23 to 40 mg/mm/s across the lots tried).
- `FT-0` has no hopper to simulate: a hand-pushed bar is not the DEM's steady 40 mm/s blade.
- `PR266`'s roller dose is not modeled, because the roller's flutes are not drawn.
- The 316L DEM re-run (`powder_rerun_dem.py`) of PR 355's geometry was started by the first run and not saved.
- Issue 413's doses are single runs of a 1 mm slice. The stroke's surge, the heap dragged off the slit, is the least
  certain part. Past the DEM's 0.3 s of the stroke, the stroke and the return are extrapolated at the run's last
  0.1 s's rate. The Ø25 sleeve is read off the Ø40's runs over its 30 mm outlet at its 0.06 s pulse (an estimate).
- No run has the shutter, a narrower slit for 316L, AlSi10Mg with no pulse, a drier or more cohesive lot, or layers
  of 50 µm and more.
