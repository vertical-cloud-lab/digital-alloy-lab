# Wall distortion and interlayer temperature (issue 469)

A 60 x 40 x 2 mm wall (80 layers of 0.5 mm, 2 mm bead, bidirectional passes at 10 mm/s) built on a
150 x 150 x 10 mm plate, in NAB (C95800), CuNi 70/30 (C71500) and pure Cu, on a plate held at 25, 200 or 400 °C.
A transient 3D thermal model with layer-by-layer activation feeds a 2D thermo-elastic-plastic finite-element model
with element birth. Every number below comes from these scripts, a cited source, or is labeled "estimate".

## Answers first

<!--WALL-ANSWER-->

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
  solidification. Material above the solidus has its stress and plastic strain reset (melting). As sensitivity
  cases: birth at the thermal snapshot temperature, and remelting of the layer below.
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

<!--WALL-ENERGY-->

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

<!--WALL-CONV-->

## Re-running

```bash
python validate_thermal.py   # ~10 s
python validate_mech.py      # ~5 s
python run_wall.py main      # 9 cases (3 alloys x 3 preheats), free and clamped: ~12 min per case on one core
python run_wall.py extra     # dwell, contact, yield/birth/remelt variants, resolution checks: ~30 min on 2 cores
python run_wall.py summary   # out/summary.md and out/summary.csv from out/cases/*.json
python make_figures.py       # figures/wall_*.png
```

`WALL_PROCS` sets the number of parallel cases (default 2). Python 3.12 with numpy, scipy and matplotlib.
Each case writes `out/cases/<id>.json` with the full interlayer history, bow profile, stress profile, solver
statistics and run times.
