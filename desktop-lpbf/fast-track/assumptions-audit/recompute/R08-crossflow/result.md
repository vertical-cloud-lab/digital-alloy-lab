# R08 result: cross-flow speed window (independent recompute)

All numbers come from `recompute.py` in this folder (run time about 9 s). Argon at 85.6 kPa and 20 C: density
1.403 kg/m3, viscosity 2.22e-5 Pa s, kinematic viscosity 1.58e-5 m2/s.

## Short answer (low / expected / high)

| Quantity | Low | Expected | High |
|---|---|---|---|
| 1. Mean exit speed at 86 L/min through 120 x 4 mm | 2.99 m/s (86 L/min is actual flow) | 2.99 m/s | 3.79 m/s (if 86 is standard L/min at 0 C; 3.53 at 20 C) |
| 1. Jet Reynolds number (slot height) | 755 | 755 | 959 |
| 1. Free-stream speed at plate trailing edge (x = 58 mm) | 1.9 m/s (free-jet decay) | 2.7 m/s (turbulent wall jet) | 3.0 m/s (laminar, barely decays) |
| 1. Mean speed 1-2 mm above bed, leading edge (x = 7 mm) | 2.9 | 2.9 | 3.0 m/s |
| 1. Same, trailing edge (x = 58 mm) | 1.9 | 2.3-2.7 | 2.7 m/s |
| 2. Speed needed (1-2 mm above bed) for spatter/fume removal, 200-400 W Al | 0.5 m/s | about 2 m/s | 3.5 m/s |
| 3. Friction velocity at which powder starts to lift, AlSi10Mg 20-63 um | 0.07 m/s (no cohesion) | 0.19 m/s (smallest value over the size range, Shao-Lu with cohesion; 0.28 for 20 um) | 0.24 m/s (min), 0.37 m/s (20 um) |
| 3. Same, 316L | 0.12 m/s | 0.25 m/s | 0.29 m/s |
| 3. Free-stream speed at the plate edge that reaches the AlSi10Mg threshold | 1.8 m/s (laminar) | 2.3 m/s | 2.9 m/s (turbulent, nozzle floor boundary layer started 50 mm upstream) |
| 3. Same for 316L | 2.5 m/s | 3.0 m/s | 3.8 m/s |
| 4. Flow (actual L/min) at which the trailing-edge speed meets the removal need | 63 (2 m/s, turbulent) | 77 (2 m/s, laminar) | 92 (2 m/s, free-jet decay) |
| 4. Flow at which the leading edge starts to lift AlSi10Mg | 52 | 66 | 83 (104 with a 50 mm run-up) |
| 4. Flow at which 316L starts to lift | 73 | 87 | 110 |

Bottom line: at 86 L/min (about 3.0 m/s) the speed over the plate meets the removal need everywhere (about 2.3-2.7 m/s
at the downstream end of the plate against the 2 m/s requirement), but the leading edge of the plate sits at or above the
modeled lift threshold for AlSi10Mg (threshold flow 52-83 L/min, expected 66). There is no comfortable window for AlSi10Mg
at 86 L/min. The overlap of "enough to remove" (63-92 L/min for 2 m/s) and "below lift" (52-83 L/min, up to 104 with a long
nozzle run-up) is at best 63-83 L/min and may be empty. For 316L the window is wider (63-92 against 73-110), so 86 L/min
is inside it. A single flow of about 60-70 L/min (2.1-2.4 m/s exit) is the best compromise for AlSi10Mg. Below that, spatter removal falls
under 2 m/s at the trailing edge. During recoating (loose, freshly spread layer, no need for fume removal) a much lower
flow is justified: under about 30 L/min (u* under 0.13 m/s) is below even the weight-only lift limit for AlSi10Mg.

## Assumptions and sources

### 1. Exit speed and decay

- Exit speed U0 = Q/(W b) = (86/60000 m3/s)/(0.12 x 0.004 m2) = 2.99 m/s. The 86 L/min is a "flow" at about 85.6 kPa; flow meters
  and regulators are often in standard L/min (101.325 kPa, 20 or 0 C), which would raise the actual flow by 1.18-1.27
  (3.53-3.79 m/s). I couldn't tell which; 2.99 m/s equals a round 3.0 m/s, so I took actual as expected.
- The Reynolds number is 755 on slot height (1,461 on hydraulic diameter): laminar-to-transitional. A screened, low-turbulence
  exit can stay laminar for some distance, a plane jet or wall jet at this Re usually becomes turbulent within a few slot heights.
  Because I could not decide, I computed both:
  - Laminar: a finite-difference boundary-layer march (parabolic Prandtl equations, top-hat exit profile, wall at the
    bed, open top), checked against the Blasius flat-plate value (0.386 vs 0.392 m/s at x = 2 mm). Textbook basis:
    Schlichting & Gersten, Boundary-Layer Theory, 9th ed., ch. 9 (laminar wall jet, Glauert 1956, J. Fluid Mech. 1, 625,
    doi:10.1017/S0022112056000411). A laminar jet barely decays here: Um falls from 2.99 to 2.96 m/s over 58 mm, and the jet
    thickens from 4 mm to a half-width of 5.4 mm.
  - Turbulent: Um/U0 = min(1, 3.5 sqrt(b/x)) for a wall jet (Verhoff 1963; Launder & Rodi 1983, Annu. Rev. Fluid Mech. 15, 429;
    Rajaratnam, Turbulent Jets, 1976, ch. 9) or 2.4 sqrt(b/x) for a free plane jet (Pope, Turbulent Flows, 2000, ch. 5;
    Rajaratnam ch. 2). The constants are quoted from memory; I treat the 2.4-3.5 spread as the uncertainty. The core ends at 24-49 mm.
    Outer-layer growth is 0.073 per unit x, inner peak at 0.16 of the half-width, and a 1/7-power profile inside.
- Result: the speed 1-2 mm above the bed is 2.9 m/s at x = 7 mm, and 2.3 (laminar, because the wall layer there is 3 mm thick)
  to 2.7 m/s (turbulent wall jet), or 1.9 m/s (free-jet decay) at x = 58 mm. At mid-plate (32.5 mm): 2.7 (laminar), 3.0
  (wall jet), 2.5 (free jet). Plate at 200 C: near-wall gas is hotter, with viscosity up about 1.4x and density down 0.6x.
  This thickens the sublayer and lowers the shear a little (not modeled; I'd take about -10 percent on u*).
- Not modeled: the pack of screens and pin (they set exit turbulence and profile uniformity), collector suction (pulls the
  flow along at the far edge), the 7 mm gap (treated as a continuous wall), and the unknown run-up length L0 of the nozzle-floor
  boundary layer inside the nozzle, which I bounded at 0 to 100 mm. L0 is the main driver of the lift-onset flow.
- Small bed: the same exit speed through 45 x 4 mm takes 32 L/min.

### 2. Removal need

- Sources found by search (abstracts only; I did not obtain full texts, so these are as reported by the abstracts and a
  review, not read page by page):
  - Anwar & Pham 2017, J. Mater. Process. Technol. 240, 388 (doi:10.1016/j.jmatprotec.2016.10.015): higher flow carries more spatter
    to the outlet; about 3.5 m/s was the maximum before their powder was carried off the bed (as quoted by a chapter at
    https://link.springer.com/chapter/10.1007/978-3-030-54334-1_14).
  - Influence of shielding gas flow on pore evolution in AlSi10Mg/In718 by LPBF, J. Mater. Res. Technol. 2024,
    https://www.sciencedirect.com/science/article/pii/S2238785424012341: pores in both alloys were eliminated at 2.0 m/s.
  - Ladewig et al. 2016, Additive Manufacturing 10, 1 (doi:10.1016/j.addma.2016.01.004): redeposition probability rises when
    the local speed is too low; the paper stresses the local profile. I did not get its numbers.
  - Reijonen et al. 2020, Additive Manufacturing 32, 101030 (doi:10.1016/j.addma.2019.101030): low speed brings porosity and
    plume attenuation; I did not get the numbers.
  - CFD-DPM optimum of 0.57 m/s for Inconel 718 (Materials 2026, 19, 917, doi:10.3390/ma19050917): a lower bound, a simulation for a different alloy.
  - Review: https://iopscience.iop.org/article/10.1088/2515-7639/ae2a70
- Range: 0.5 (low, simulation optimum), about 2 (expected: AlSi10Mg pores gone), 3.5 m/s (high; the upper end of what
  papers report as workable). Reported speeds are machine-specific and measured at different heights (near-bed anemometry
  versus the whole inlet), so mapping them to "mean speed 1-2 mm above bed" carries a factor of about 1.5.
  Higher laser power (400 W) makes more spatter and plume, so I put it at the upper half of the range.

### 3. Powder lift

- Model: threshold friction velocity u*_t^2 = A_N [ (rho_p - rho) g d / rho + gamma/(rho d) ], with A_N = 0.0123 and
  cohesion gamma = 1.65e-4 to 3e-4 N/m (Iversen & White 1982, Sedimentology 29, 111; Shao & Lu 2000, J. Geophys. Res. 105, 22437,
  doi:10.1029/2000JD900304). Without cohesion it is Bagnold's u*_t = A sqrt((rho_p - rho) g d / rho) with A about 0.1 (Bagnold 1941,
  The Physics of Blown Sand and Desert Dunes). Densities: AlSi10Mg 2,670, 316L 7,900 kg/m3 (handbook values).
- Results (m/s, gamma 1.65e-4 and 3e-4): AlSi10Mg: 20 um 0.28/0.37, 30 um 0.24/0.31, 45 um 0.21/0.26, 63 um 0.19/0.24. 316L: 20 um 0.29/0.38,
  30 um 0.26/0.33, 63 um 0.26/0.29. Powder starts to lift at the lowest threshold in the size range (the coarse AlSi10Mg end, the
  fines for 316L), so I used the minimum over 20-63 um.
- Caveats: these laws were fitted to natural sands and dust of 50-1,000 um. For metal powders in a layer
  30 um deep (about one particle diameter, particles shielded by neighbors, rough or smooth substrate beneath) the threshold may differ. Cohesion is large for 20 um powder (van der Waals,
  capillary bridges, humidity), which is why the 20 um end is highest. Published LPBF pickup work (for example
  "Influence of Gas Flow Speed on Laser Plume Attenuation and Powder Bed Particle Pickup in LPBF", JOM 2020, which I
  could not retrieve) is the empirical check; Anwar & Pham's 3.5 m/s is a machine-specific ceiling in a measured-speed
  sense, above my laminar onset (about 1.8-2.3 m/s free stream), so the onset could be conservative. Treat the first
  lift as lone particles moving, not a denuded track.
- Translation to free stream: u* at the leading edge of the plate, x = 7 mm, is the largest on the plate (shear falls as the
  jet widens). Laminar: u*/U0 = 0.095 (0.332/sqrt(Re_x) boundary layer from the nozzle exit; the march gives 0.283 m/s at 2.99 m/s).
  Turbulent, L0 = 0: 0.083 (0.247 m/s). Turbulent, L0 = 50 mm: 0.067 (0.200 m/s). Thresholds then require U0 = 1.8-2.9 m/s (AlSi10Mg) and
  2.5-3.8 m/s (316L), expected 2.3 and 3.0 m/s.
- The wall shear at the plate's leading edge already exceeds the weight-only (cohesionless) threshold at 20-30 L/min.

### 4. Window and thresholds that change the decision

- Removal need met (2 m/s at x = 58): 63 (turbulent) / 77 (laminar) / 92 (free-jet decay) L/min. If the true need is 0.5 m/s, 16-29 L/min is enough; if 3.5 m/s,
  110-160 L/min, which would have no window at all.
- Lift onset: AlSi10Mg 52 / 66 / 83 L/min (104 with a 50 mm run-up); 316L 73 / 87 / 110 L/min; weight-only lower bound 13-26 L/min.
- Decision thresholds:
  - If the nozzle's floor boundary layer is thick (run-up of 50 mm or more), 86 L/min is inside the AlSi10Mg window
    (lift at 83-104 L/min). If it starts at the exit (laminar or turbulent, L0 = 0), 86 L/min is 20-60 percent over the onset. A short measured test is
    cheap: raise the flow in steps on a spread layer and watch for particle motion.
  - 86 L/min stays acceptable for 316L; for AlSi10Mg consider 60-70 L/min, if the process needs 2 m/s or less.
  - If the removal need is really 3.5 m/s, no safe window exists for AlSi10Mg; changing nozzle geometry (a lower slot to raise
    speed in the plume zone only, or flow that is split between recoat and exposure) would be required.
  - Recoating: with a freshly spread layer and no fume source, drop to under about 30 L/min (u* about 0.13 m/s), or ramp the flow
    only after the recoater leaves. The pickup threshold of loose powder in the spreading zone is lower than that of a
    compacted bed.
- Argon use at 86 L/min: 5.2 m3/h actual (4.4 m3/h standard).
