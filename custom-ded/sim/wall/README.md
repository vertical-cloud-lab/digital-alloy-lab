# Wall distortion and interlayer temperature (issue 469)

A 60 x 40 x 2 mm wall (80 layers of 0.5 mm, 2 mm bead, bidirectional passes at 10 mm/s) built on a
150 x 150 x 10 mm plate, in NAB (C95800), CuNi 70/30 (C71500) and pure Cu, on a plate held at 25, 200 or 400 °C.
A transient 3D thermal model with layer-by-layer activation feeds a 2D thermo-elastic-plastic finite-element model
with element birth. Every number below comes from these scripts, a cited source, or is labeled "estimate".

## Answers first

**Interlayer temperature** ([`figures/wall_interlayer.png`](figures/wall_interlayer.png)): the mean of the top
layer when the next pass starts, with a 5 s dwell. NAB and CuNi absorb 300 W and Cu absorbs 700 W.

| Alloy | Plate | Layer 1 | Layer 10 | Layer 40 | Layer 80 | Wall foot, end of build |
|---|---|---|---|---|---|---|
| NAB | 25 °C | 43 °C | 84 °C | 308 °C | 480 °C | 97 °C |
| NAB | 200 °C | 214 °C | 236 °C | 406 °C | 539 °C | 237 °C |
| NAB | 400 °C | 409 °C | 411 °C | 525 °C | 611 °C | 395 °C |
| CuNi 70/30 | 25 °C | 51 °C | 130 °C | 444 °C | 620 °C | 111 °C |
| CuNi 70/30 | 200 °C | 219 °C | 269 °C | 516 °C | 656 °C | 245 °C |
| CuNi 70/30 | 400 °C | 413 °C | 434 °C | 612 °C | 693 °C | 397 °C |
| Pure Cu | 25 °C | 35 °C | 64 °C | 116 °C | 261 °C | 100 °C |
| Pure Cu | 200 °C | 209 °C | 230 °C | 277 °C | 413 °C | 256 °C |
| Pure Cu | 400 °C | 407 °C | 415 °C | 452 °C | 577 °C | 428 °C |

- **The top of the wall keeps heating for the whole build:** no case reaches a steady state in 80 layers. NAB
  passes 300 °C at layer 39 and CuNi at layer 24 on a cold plate, and both end at 480-690 °C. Pure Cu stays far
  cooler (261 °C at layer 80 on a 25 °C plate) despite 2.3x the power, because its conductivity is 10x higher.
- **In NAB and CuNi, preheat lifts the bottom of the wall much more than the top.** From a 25 °C to a 400 °C
  plate, layer 10 gains 300-330 °C but layer 80 gains only 70-130 °C. At the top the wall's own conduction and
  losses set the temperature, not the plate. In Cu the whole wall follows the plate (+350 °C at layer 10,
  +316 °C at layer 80), because its conductivity ties the top to the plate.
- **Link to Liu et al. 2023** (doi:10.1016/j.jmapro.2022.11.064: blue DED pure Cu, 99.6% dense at 1,000 mm³ and
  94.1% at 8,000 mm³ with the same settings; abstract only, mechanism not retrieved). Fixed parameters do not fix
  the thermal state. On a 25 °C plate the Cu interlayer temperature climbs from 35 °C (layer 1) to 261 °C (layer 80),
  and on a 200 °C plate from 209 to 413 °C. The melt-pool study (`../meltpool/README.md`) finds that 1 kW IR makes
  Cu walls only at 400 °C preheat and 1.5 kW only at 200 °C. The interlayer temperature is the preheat the next
  layer sees, so a Cu wall on a cold plate runs below 200 °C for its first 63 layers and sits outside the
  1.5 kW IR window for most of its height. A part whose size changes how much heat it sinks or stores moves
  across that boundary in the same way. Either reading of Liu's result (a bigger part sinking more heat, or
  storing more) fits a swing of this size.

**Plate bow and residual stress** ([`figures/wall_bow.png`](figures/wall_bow.png),
[`figures/wall_stress.png`](figures/wall_stress.png)): bow of the 10 mm plate over 150 mm after cooling to 20 °C.

| Alloy | Plate | Bow, free plate (mm) | Bow, clamped then released (mm) | Peak wall stress, free (MPa) |
|---|---|---|---|---|
| NAB | 25 °C | 0.107 | 0.099 | 138 |
| NAB | 200 °C | 0.100 | 0.111 | 130 |
| NAB | 400 °C | 0.095 | 0.211 | 145 |
| CuNi 70/30 | 25 °C | 0.063 | 0.058 | 84 |
| CuNi 70/30 | 200 °C | 0.062 | 0.197 | 73 |
| CuNi 70/30 | 400 °C | 0.060 | 0.343 | 83 |
| Pure Cu | 25 °C | 0.069 (not converged, excluded) | 0.019 | 58 |
| Pure Cu | 200 °C | 0.043 | 0.196 | 51 |
| Pure Cu | 400 °C | 0.045 | 0.303 | 36 |

- **Free plate: 0.04-0.11 mm**, nearly the same at every preheat (NAB 0.08-0.17 mm across the yield-strength
  and birth assumptions; see Sensitivities). NAB bows most (0.10 mm) because its yield
  strength lets the wall pull hardest. The Cu free-plate run at 25 °C is excluded: it did not converge, and its
  profile has spurious kinks (see Convergence). The beam estimate with the whole wall at room-temperature yield gives
  NAB 0.111 mm, CuNi 0.044 mm and Cu 0.029 mm. The FE bows for Cu and CuNi are above that (0.043-0.063 mm), which
  points to yielding in the plate under the wall as well.
- **Rigid clamps on a hot plate make it worse:** 0.11-0.34 mm after release at 200-400 °C preheat (0.20-0.34 mm
  except NAB at 200 °C), against 0.02-0.10 mm at 25 °C. Clamps that hold the plate to a cold frame stop it contracting as it cools from the
  preheat, and it stretches plastically.
- **Residual stress:** the wall is in tension along its length everywhere, highest at the top and near the
  foot. It peaks at 130-145 MPa in NAB (about half the 262 MPa cast yield), 73-84 MPa in CuNi and
  36-58 MPa in Cu.
- **Decisions this affects:**
  1. **Interlayer temperature control.** A fixed 5 s dwell lets NAB and CuNi climb past 500 °C. With no dwell,
     the top of a NAB wall nears its solidus (about 1,000 °C or more), and Cu reaches 740 °C. A 20 s dwell holds
     NAB to 216 °C and Cu to 73 °C, but more than doubles the build time. Gate each layer on a pyrometer reading
     of the top layer (or ramp the power down with height) rather than fixing the dwell. For Cu the problem runs
     the other way: keep the plate at 400 °C so that the bottom of the part starts inside the window.
  2. **Preheat costs no extra bow on a free plate,** so the 400 °C heater stays.
  3. **Fixturing.** Let the plate float on the heater (pins or slots to locate it, clamps that move with the
     heater) instead of clamping it to the cold frame.
  4. **Plate thickness.** 10 mm is enough for walls like this: at most 0.11 mm of bow when free, well inside a
     0.5 mm machining allowance (estimate).

## Method

**Thermal** ([`thermal.py`](thermal.py)).

- **Grid:** 3D finite volumes on a half model (symmetry plane through the wall's mid-thickness). Wall cells are
  1 mm along the wall by 1 mm (half the bead) by 0.5 mm (one layer). Plate cells grow from 0.5 mm under the wall
  to 6-8 mm at the edges. About 13,600 cells at 80 layers.
- **Deposition:** cells are switched on 10 mm at a time (a segmented moving line source). Each segment receives
  the absorbed power for the 1 s the head takes to cross it, in two implicit steps. New material is born at 25 °C
  (cold powder, estimate) and is heated through melting by the source. Passes alternate direction, with a 5 s
  dwell after each pass (11 s per layer, 880 s per wall), then 600 s of cooling.
- **Material:** temperature-dependent conductivity and heat capacity, with latent heat spread over the
  solidus-liquidus range (at least 20 K). Data are copied from the melt-pool study's
  `../meltpool/materials.py` into [`props.py`](props.py).
- **Losses:** convection at 15 W/m²K (estimate) plus radiation (emissivity 0.3 for Cu and 0.4 for CuNi/NAB,
  estimates) from every exposed face. The plate bottom couples to the heater (held at the preheat) through a
  contact conductance of 300 W/m²K (estimate; 100 and 1,000 are run as sensitivities).
- **Absorbed power:** 300 W for NAB and CuNi (1 kW IR at about 0.3 effective coupling) and 700 W for Cu (about
  1 kW blue at 0.6-0.7, or 2 kW IR at 0.35). Both are estimates consistent with the melt-pool study's windows.
- **Solver:** implicit Euler with two Newton passes on the enthalpy, conjugate gradients with a Jacobi
  preconditioner. Every run reports its energy balance.

**Mechanical** ([`mech.py`](mech.py)).

- **Section:** 2D generalized plane stress in the vertical section through the wall's center line. The plate's
  out-of-plane thickness is its full 150 mm width and the wall's is 2 mm.
- **Elements:** four-node quadrilaterals with selectively reduced shear integration.
- **Material:** J2 plasticity with linear isotropic hardening (1% of E, estimate) and a plane-stress return
  mapping (Simo and Hughes) with its exact consistent tangent. Newton iterations use a backtracking line search.
- **Temperatures:** the thermal model's temperatures at the end of each pass and the end of each dwell (two
  increments per layer, 160 per wall), averaged across the plate width for the plate. These are followed by
  three increments of cooling to 20 °C.
- **Properties:** E, CTE and room-temperature yield from CDA and Concast data sheets (in [`props.py`](props.py)).
  E falls to 55% and the yield strength to 2% at the solidus (estimates).
- **Element birth:** each new layer is born stress-free at the solidus, so it carries its full shrinkage from
  solidification. Material above the solidus has its stress and plastic strain reset (melting). As a
  sensitivity case, layers are born at the thermal snapshot temperature instead.
- **Supports:** two cases.
  - **Free:** the plate rests on the heater, held only enough to stop rigid-body motion.
  - **Clamped:** the plate's edges beyond ±65 mm are held rigidly, as by clamps to a cold frame, and released
    after cooling.
- **Bow:** the largest deflection of the plate bottom from the straight line through its ends, over the 150 mm
  length.

## Validation

**Thermal against analytic solutions** ([`validate_thermal.py`](validate_thermal.py), `out/validate_thermal.json`).
These run on the model's own plate grid and time steps, with constant properties.

| Check | Model error |
|---|---|
| Slab with a constant top flux and an insulated bottom (Carslaw and Jaeger 1959, section 3.3); 387 K rise in 60 s; 0.5 s steps as in the passes | 0.83 K max (0.21% of the rise) |
| same, 0.125 s steps | 0.26 K max (0.07%) |
| Newtonian cooling of the plate by convection (Biot number 0.003), steps growing to 50 s | 2.2 K max over a 375 K drop (0.6%) |
| same, steps up to 5 s | 0.58 K (0.16%) |

**Energy balance, every run:** the change in stored energy matches the absorbed input minus the losses to within
-0.6% to +1.3% across the nine main cases (`energy` in each case file). CuNi has the largest error.

**Mechanical against closed forms** ([`validate_mech.py`](validate_mech.py), `out/validate_mech.json`).

| Check | FE | Exact | Error |
|---|---|---|---|
| Bimetal: a 20 mm tall wall on the full plate length with a uniform -0.1% eigenstrain, elastic (Timoshenko beam solution) | 0.02511 1/m | 0.02586 1/m | -2.9% in curvature |
| same, 5 mm tall wall | 0.005671 1/m | 0.005696 1/m | -0.4% |
| Bar held at both ends, heated to 600 °C and cooled, perfectly plastic NAB: residual stress equals the yield strength | 262.0000 MPa | 262 MPa | 1e-5% |

The tall-wall error is shear deformation of the stubby section, which beam theory leaves out.

**Bow against measurements.** No published bow measurement matches these alloys and this geometry closely
enough to reproduce. The closest are Jardin et al. 2020 (Metals 10:1554), an M4 high-speed-steel wall whose bow
is driven by martensite, and Soffel et al. 2021 (Int. J. Adv. Manuf. Technol. 117:2083), which uses a 2 mm
substrate. The bow is therefore checked against a beam estimate instead: the whole wall section pulls on the
plate at its room-temperature yield strength, acting at the wall's mid-height (NAB 21.0 kN, giving a 0.111 mm bow;
CuNi 11.0 kN, 0.044 mm; Cu 5.5 kN, 0.029 mm).

## Convergence and solver checks

**Resolution,** on a 20-layer (10 mm) NAB wall on a 25 °C plate, free:

| Variant | Interlayer at layer 20 | Bow | Peak wall stress |
|---|---|---|---|
| Base: 1 mm wall cells, 10 mm segments in 2 steps, 2 FE increments per layer | 154.3 °C | 0.0520 mm | 282 MPa |
| Half the time step (5 mm segments, 4 steps each) | 152.3 °C | 0.0519 mm | 282 MPa |
| Half the wall cell (0.5 mm along the wall) | 154.2 °C | 0.0520 mm | 284 MPa |
| Twice the FE increments (mid-pass and mid-dwell snapshots added) | 154.3 °C | 0.0533 mm | 301 MPa |

The interlayer temperature converges to 1.3%. The bow converges to 2.5%, limited by the load increments. The peak
stress, a single-element value, converges to 7%.

**Newton iterations.** In the 20-layer runs, 0-2 of 43 increments hit the 40-iteration cap. The rest converged to
a relative residual of 1e-4 (95th percentile below 1e-4), and the bows still agree to 0.2%. In the 80-layer
free-plate runs the worst increment stopped at a relative residual of 0.1-1.9; the clamped runs stopped at 0.06 or
better. The free-plate results agree across preheats with one exception: Cu on a 25 °C plate, whose deflection
profile has spurious kinks at ±60 mm. That run is excluded (hatched in the figure).

**Heater contact.** A contact conductance of 100 or 1,000 W/m²K instead of 300 changes the layer-80 interlayer
temperature by +12 / -6 °C for NAB on a 25 °C plate (492 / 474 °C against 480 °C), and by +9 °C for Cu on a
400 °C plate at 100 W/m²K (586 °C against 577 °C).

## Sensitivities

**Dwell between passes** (25 °C plate, free plate):

| Alloy | Dwell | Interlayer, layer 10 | Layer 40 | Layer 80 | Bow (mm) | Build time |
|---|---|---|---|---|---|---|
| NAB | 0 s | 315 °C | 671 °C | 1061 °C | 0.114 | 8.0 min |
| NAB | 5 s | 84 °C | 308 °C | 480 °C | 0.107 | 14.7 min |
| NAB | 20 s | 43 °C | 108 °C | 216 °C | 0.099 | 34.7 min |
| Pure Cu | 0 s | 190 °C | 456 °C | 740 °C | 0.045 | 8.0 min |
| Pure Cu | 5 s | 64 °C | 116 °C | 261 °C | 0.069 (not converged, excluded) | 14.7 min |
| Pure Cu | 20 s | 44 °C | 48 °C | 73 °C | 0.041 | 34.7 min |

Dwell is the strongest lever on the interlayer temperature, and it barely touches the bow:

- **NAB:** 20 s holds the top to 216 °C at layer 80. With no dwell the top climbs past 1,000 °C toward the
  1,043 °C solidus, so the last layers would hardly solidify between passes and the wall would slump. Treat that
  no-dwell value as indicative: the run's energy balance is off by 11%, because the top sits in the melting
  range, where two Newton passes are not enough. Every other run is within 1.3%.
- **Pure Cu:** 740 °C with no dwell, 261 °C at 5 s and 73 °C at 20 s.
- **Cost:** a 20 s dwell more than doubles the build time of this wall, from 14.7 to 34.7 min.

**Mechanical assumptions** (NAB, 25 °C plate, free plate):

| Variant | Bow (mm) | Peak wall stress (MPa) |
|---|---|---|
| Base: cast yield 262 MPa, layers born at the solidus | 0.107 | 138 |
| As-deposited yield, 450 MPa (all temperatures scaled) | 0.169 | 286 |
| Layers born at the end-of-pass thermal snapshot temperature | 0.084 | 134 |

Yield strength is the largest mechanical unknown. Laser-DED NAB is stronger as deposited than cast (yield
455-650 MPa, Fraunhofer IPK via the PR 245 survey). At the low end of that range the bow rises from 0.107 to
0.169 mm (+58%) and the peak wall stress roughly doubles, to 286 MPa. Birth at the cooler snapshot temperature
gives less shrinkage and 0.084 mm (-21%). For NAB on a free plate the bow is therefore 0.08-0.17 mm.

In the 80-layer runs where the solver statistics were recorded (the dwell and variant runs), 0-9 of 163
increments stopped at the iteration cap.


## Uncertainty

- **Absorbed power** (estimate, ±30%): the interlayer temperatures scale roughly with it, and so does the
  heat-accumulation slope.
- **Hot strength and modulus** (estimated curves): set the bow and stress level. The yield sensitivity is +58%
  for NAB (Sensitivities).
- **Birth temperature:** -21% on the bow (Sensitivities).
- **2D section:** the plate is averaged across its 150 mm width, so local yielding of the plate next to the wall
  is smeared out. The 3D CalculiX job in [`../cluster`](../cluster) checks this.
- **Segmented heat source:** heat arrives as 10 mm segments, so peak temperatures under the beam are
  underpredicted. The interlayer temperatures, which are what the design needs, are not affected.
- **Overall:** about -25% / +60% on the bow (yield strength dominates) and ±15% on the interlayer temperature
  rise (estimates).

## Re-running

```bash
python validate_thermal.py   # ~10 s
python validate_mech.py      # ~5 s
python run_wall.py main      # 9 cases (3 alloys x 3 preheats), free and clamped: 11-26 min each, 80 min on 2 cores
python run_wall.py extra     # resolution checks, dwell, contact, yield and birth variants: about 25 min on 2 cores
python run_wall.py summary   # out/summary.md and out/summary.csv from out/cases/*.json
python make_figures.py       # figures/wall_*.png
```

`WALL_PROCS` sets the number of parallel cases (default 2). Python 3.12 with numpy, scipy and matplotlib.
Each case writes `out/cases/<id>.json` with the full interlayer history, bow profile, stress profile, solver
statistics and run times.
