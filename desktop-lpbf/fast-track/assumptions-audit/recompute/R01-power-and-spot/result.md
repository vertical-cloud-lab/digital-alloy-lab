# R01 result: laser power and spot size at the plate

Every number comes from `recompute.py` (run it; it prints all of them). I used no file outside this folder. Web access was
limited to one search for Corning 7980 properties. Several inputs below are typical values I could not pin to a datasheet;
each is marked and bounded.

## Short answer (low / expected / high)

| Quantity | Low | Expected | High |
|---|---|---|---|
| Power at plate, 400 W set, clean, uncoated slide | 321 W (80 %) | 345 W (86 %) | 362 W (91 %) |
| Same, AR-coated slide | 340 W | 367 W | 387 W |
| Same, sooted slide (soot costs 30 / 10 / 3 %) | 225 W | 310 W | 351 W |
| 1/e² spot diameter at focus | 69 um | 73 um (76 um at M² 1.1) | 95 um (worn laser, M² 1.3) |
| Plate offset from focus for +5 % diameter | +-1.08 mm | +-1.19 mm | +-1.63 mm |
| Plate offset for +10 % diameter | +-1.54 mm | +-1.70 mm | +-2.33 mm |
| Field curvature, over the used field (assumed) | +-0.1 mm | +-0.2 mm | +-0.5 mm |
| Spot elongation from off-axis angle (18 deg at the far corner) | 0.2 % | up to 5 % radial | 5 % |
| Focus shift from window + slide (paraxial, away from lens) | 1.86 mm | 1.86 mm | 1.86 mm (0.31 mm of it from the slide) |
| Thermal-lens focus shift, clean window + clean slide | 0.15 mm | 0.95 mm | 6 mm |
| Thermal-lens focus shift, sooted slide | 0.9 mm at 0.01 % soot absorption | tens of mm at 1 % | far beyond the 1.2 mm limit |

Main findings:
1. Power is not the problem: about 345 W reaches the plate, so a 400 W laser has real margin over the 300 W alternative only
   if the slide stays clean. A sooted slide costs 10 to 30 % in transmission alone.
2. The window and slide move focus 1.86 mm farther from the lens. That exceeds the whole +-1.19 mm 5 % depth of focus, so it
   is a required calibration offset (assembly sets the plate at the shifted focus, not the lens's nominal one).
3. **The thermal lens decides the slide question.** The focus moves by more than the depth of focus when only about 54 mW
   (134 ppm of 400 W) is absorbed in the window plus slide. A clean window plausibly absorbs 5 to 200 mW, so even a clean
   one is marginal. Any soot that absorbs more than about 0.013 % of the beam puts the focus out of the 5 % band. That is
   far below anything visible. The slide needs to be changed on a short schedule, or the focus actively corrected, or
   power monitored. A monitor is cheap insurance.

## Assumptions

### 1. Power chain
- **Collimator** 0.98 / 0.995 / 1.00. If the 400 W is rated at the collimator output (IPG states power at the output
  connector or collimator), use 1.00. Not pinned down; a worn used unit could be lower.
- **Galvo mirrors**, each 0.97 / 0.985 / 0.995. Dielectric or metal 1064 nm coatings are typically 98.5 to 99.5 % R; the
  2003 age and the unknown coating justify a lower bound. SCANLAB does not publish a per-mirror reflectance that I found.
- **F-theta** 0.94 / 0.96 / 0.98. Datasheet says over 96 % (given in the brief). Low reflects aging, haze and contamination
  of an old used lens. High uses the datasheet number with typical margin.
- **Window**, Fresnel from n = 1.4496 (Corning 7980 at 1064 nm is 1.449633; Corning HPFS brochures,
  https://www.corning.com/media/worldwide/csm/documents/HPFS_Product_Brochure_All_Grades_2025_11.pdf), coated surfaces
  R = 0.5 / 0.25 / 0.1 % each (typical broadband NIR coatings; Edmund's own #29-606 curve not checked), bulk absorption
  20 ppm/cm. Transmission 0.990 / 0.995 / 0.998.
- **Slide uncoated**: R = ((n-1)/(n+1))² = 3.37 % per surface, incoherent two-surface T = 0.935. An AR coat (R 0.25 %)
  would give 0.995 and so gain about 6 points, 345 W to 367 W (+22 W), and remove a 13.5 W ghost beam sent back toward the
  scanner. Wavelength-scale etalon effects average out: the slide's optical path (2.9 mm) exceeds the laser's coherence
  length for a roughly nanometer linewidth (my estimate).
- **Soot** 0.70 / 0.90 / 0.97 extra transmission. This is a guess for a few build hours; no source. It is bounded by the
  thermal result in item 4, which matters much more.

### 2. Spot size and depth of focus
- Gaussian optics: w0 = M² lambda f / (pi w_in), with w_in = 2.5 mm, f = 254.4 mm, lambda = 1.07 um, M² 1.05 to 1.1. Result
  73 to 76 um diameter, Rayleigh range 3.7 to 3.9 mm. Depth for +5 % diameter is zR*sqrt(1.05²-1) = +-1.19 mm; +10 % is
  +-1.70 mm. Source: any laser-optics text (Siegman, *Lasers*, ch. 17; Saleh and Teich ch. 3). The 5 mm collimated beam is
  under-filling a lens designed for 20 mm: the same lens at 20 mm would make 19 um with a 0.08 mm depth, so the large
  depth here comes from the small beam and costs a spot four times larger.
- Not pinned down: the 5 mm 1/e² figure's tolerance (I used +-0.25 mm), M² of a used laser (1.3 for the high bound), and the
  lens's real effective focal length at 1070 nm (the 6 nm shift from 1064 is negligible, under 0.1 mm).
- **Field curvature**: I could not find the F-Theta-Ronar datasheet's value. Bound: a lens designed to hold a 20 mm beam
  in focus (+-0.08 mm for 5 %) over its field must have curvature of order 0.1 mm; I assume +-0.1 / 0.2 / 0.5 mm for a lens
  this old. Even the high value is under half the depth for this beam.
- **Off-axis angle**: scan angle up to r/f = 80.2/254.4 = 0.315 rad (18 deg) at the far corner (61 mm, 52 mm). The spot
  footprint is elongated by 1/cos = 1.052 radially (80 um at M² 1.1). A 0.1 mm plate-height error shifts the spot sideways
  by 32 um there (non-telecentric), which is a calibration error for the scan field correction, not a focus one.
- **Plate flatness**: budget it. Of +-1.19 mm, take off field curvature (0.2), assembly setting (about 0.3), thermal drift
  (item 4) and the layer (0.03 mm, negligible). That leaves about +-0.5 mm for flatness and tilt, ample for a ground
  plate (0.05 to 0.1 mm). Flatness is not the binding constraint; the thermal lens is.

### 3. Focus shift from the plates
- Paraxial shift t(1-1/n): window 5 mm gives 1.551 mm, slide 1.0 mm gives 0.310 mm, total 1.861 mm, away from the lens. The
  NA is 0.0098, so spherical aberration from the plates is below 1 um. At 18 deg, tangential and sagittal focus differ by
  0.19 mm (window) and 0.04 mm (slide): negligible against 1.2 mm. Lateral ray displacement is 0.54 mm (window) and 0.11 mm
  (slide) at the far corner; the scan-field calibration must be done with the window and slide in place.
- Side check (not asked): the window's Ø100 mm clear aperture (typically about 90 mm) must pass the field. With the
  scanner pupil 300 to 450 mm from the plate (unknown), the far corner ray crosses the window 40 to 53 mm off the lens
  axis. If the window is centered on the axis rather than on the field, it can clip at the larger distances.
- Decision threshold: the shift exceeds the +5 % tolerance (1.19 mm), so the assembly focus tolerance must be given relative
  to the shifted focus, and if the slide is swapped the new one must have the same thickness to within about +-0.3 mm
  (1.0 mm +-0.4 mm of glass moves focus by only +-0.12 mm, which is fine).

### 4. Thermal lens
- Model: steady-state Gaussian heat source in a plate, f_th = pi k w² / ((dn/dT)_eff P_abs) (Gordon et al. thermal lens; also
  Siegman). k = 1.38 W/(m K) (Corning HPFS brochure), dn/dT = 9.6e-6 per K (about 9 to 10 per K near 1 um; I found 9.6e-6 at
  1129 nm in a Corning-derived table, not at 1070) plus a thermal-expansion term (+3 %), w = 1.5 mm (3 mm beam), settling
  time 0.7 s. Added power sits at 152 mm above the plate; the focus shift is d²/(d+f_th). The formula is exact for bulk
  absorption (the radial quadratic coefficient does not depend on the edge); for surface absorption in the 5 mm window it is an
  upper bound within about a factor of 2.
- **Absorption values are the weakest input.** Corning's datasheets I could reach give no 1064 nm absorption. I bound bulk at
  2 / 20 / 200 ppm/cm and coating absorption at 5 / 30 / 200 ppm per surface (typical e-beam or IBS ranges, my assumption);
  a clean slide uses half of these. Edmund's coating specification and the slide's actual material (7980 grade) would pin
  these; ask Edmund for absorption in ppm at 1064 nm.
- Results (clean): window 4 / 28 / 200 mW, slide 2 / 13 / 88 mW; combined thermal lens f_th 150 m / 24 m / 3.4 m, giving
  focus shift 0.15 / 0.95 / 6.5 mm.
- Sooted: at 0.01 % absorbed (0.04 W) the shift is 0.9 mm; at 0.1 % (0.4 W) 9 mm; at 1 % (4 W) the linear model gives 58 mm
  (it saturates and the 1 mm slide at that point would reach hundreds of K and probably crack or burn off the soot). The
  linear model is valid only for shifts a few mm, but the conclusion needs no precision.
- **Does it move the focus by more than the depth of focus (1.19 mm for 5 %, 1.70 mm for 10 %)?** Clean window and slide:
  expected 0.95 mm, so close to the limit and above it at the high bound. Sooted: yes, by a large factor.
- Thresholds: absorbed power of 54 mW (134 ppm) in total gives a 5 % shift; 77 mW gives 10 %; 27 mW (67 ppm) already uses
  half the depth. For the decision "does the slide have to be changed during a build": yes, unless a measurement shows
  soot absorbing under about 0.01 % of the beam. Check by measuring focus drift (spot size on a test plate) over the first
  hour of a build, and request the window's 1064 nm absorption from Edmund. An actively purged slide, a larger
  distance to the plate, or a smaller dn/dT (fused silica is already the best common choice) would be the mitigation.
- Note for the power question: a 300 W laser reduces the thermal shift by 25 % only; it does not change the answer.

## Sources
- Corning HPFS brochure (refractive index, conductivity 1.38 W/m K, CTE 0.52 ppm/K): https://www.corning.com/media/worldwide/csm/documents/HPFS_Product_Brochure_All_Grades_2025_11.pdf
- Corning 7980 datasheet copy: https://www.uqgoptics.com/wp-content/uploads/2019/03/Corning-7980.pdf
- Temperature-dependent refractive index of fused silica: https://arxiv.org/pdf/0805.0091
- Gaussian beam relations: Siegman, *Lasers* (1986), ch. 17; Saleh and Teich, *Fundamentals of Photonics*, ch. 3.
- Plane-parallel plate focal shift and Coddington equations: Born and Wolf, *Principles of Optics*, ch. 4; Smith, *Modern Optical Engineering*, ch. 3.
- Thermal lens: J. P. Gordon et al., J. Appl. Phys. 36, 3 (1965), doi:10.1063/1.1713919.
Not verified at the primary source: pages and tables were not opened for the textbook references; collimator, mirror, coating
and soot figures are typical-value assumptions as marked.
