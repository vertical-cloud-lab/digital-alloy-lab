## 1. Process window for each laser

Scripts: `process_model.py`, `process_window.py`, `process_plots.py`. Data: [`process/`](process/). Status: AlSi10Mg
`simulated`, 316L `estimate`.

**What was computed.** For each of the 26 lasers and for AlSi10Mg and 316L: the melt pool's width and depth, the power
above which the pool keyholes, the power below which layers stop fusing, the window between the two, and the fastest
parameter set inside that window with a margin on both sides. From that set come the build rate and the time of two
reference builds: the Ø40 bed's first coupons (333 layers) and the three-bar build (366 layers).

**What it shows.**

- **At the design's 76 µm spot, a laser above 300 W buys no build rate.** The scan head tops out at 1.25 m/s, and at
  that speed the keyhole margin stops the power at 258 W in AlSi10Mg (hatch 101 µm, 13.7 cm³/h) and 291 W in 316L
  (9.7 cm³/h). Every 300, 400 and 500 W laser with that spot lands on the same set.
- **A 200 W laser is slower but inside the window for AlSi10Mg:** 10.7 cm³/h, which makes the three-bar build 4.9 h
  instead of 4.0 h. In 316L it gives 6.5 cm³/h at 0.9 m/s, and the three-bar build takes 7.6 h instead of 5.4 h.
- **The spot matters more than the rating.** With a 103 µm spot, `L1p3` (500 W) reaches 19.5 cm³/h in AlSi10Mg and
  14.3 cm³/h in 316L, and the three-bar build drops to 3.0 h and 3.9 h. With a 62 µm spot, `L1p1` (also 500 W) gets
  only 10.1 and 6.6 cm³/h, less than the 200 W backup's rate in AlSi10Mg. For the lasers that end in a QBH connector the spot is set by the collimator bought with
  them, so it is a choice and not a property of the laser.
- **Where 200 and 300 W stop** (widest hatch the rule allows at 1.25 m/s and the 76 µm spot; under 50 µm counts as
  too fine to use):

  | Alloy | Layer | 150 W | 200 W | 250 W | 300 W and up |
  |---|---|---:|---:|---:|---:|
  | AlSi10Mg | 30 µm | 53 µm | 79 µm | 98 µm | 101 µm |
  | AlSi10Mg | 40 µm | closed | 54 µm | 81 µm | 84 µm |
  | AlSi10Mg | 50 µm | closed | closed | 49 µm | 55 µm |
  | 316L | 30 µm | closed | 43 µm | 61 µm | 72 µm |
  | 316L | 40 µm | closed | closed | closed | 38 µm |

![Build rate by laser power](plots/process-build-rate-by-laser-power.png)

**How the numbers are made.** The Eagar–Tsai model in `process/meltpool.py`, unchanged: a Gaussian surface source on
a half-space with constant properties and no latent heat. Keyholing is judged with King's normalized enthalpy
([doi:10.1016/j.jmatprotec.2014.06.005](https://doi.org/10.1016/j.jmatprotec.2014.06.005)), and lack of fusion with
Tang's rule (H/W)² + (t/D)² ≤ 1 ([doi:10.1016/j.addma.2016.12.001](https://doi.org/10.1016/j.addma.2016.12.001)).
The parameter set has to keep a margin: King's number at most 22.5 and Tang's sum at most 0.45 for AlSi10Mg, 30 and
0.75 for 316L, and a hatch of at least 50 µm. Layers are 30 µm, the plate is at 200 °C, speeds run from 0.3 to
1.25 m/s in steps of 0.05 m/s, and the laser's rating is the ceiling with no optics loss. The model has no mesh and
no random numbers, so there is no seed and no mesh check for this area.

**Limits.**

- AlSi10Mg's absorptivity (0.20) is fitted to 15 published track widths, with an rms error of 0.17 in log width,
  about 20 % either way. 316L's (0.32) is fitted to the 14 tracks of Kamath 2014
  ([doi:10.1007/s00170-014-5954-9](https://doi.org/10.1007/s00170-014-5954-9)) on a 54 µm spot, and its other
  properties are rounded handbook values, so every 316L number is an estimate.
- The model has no keyhole physics. It says where keyholing starts by a published threshold, not how deep a keyhole
  goes, and it ignores spatter and denudation.
- The plateau above 300 W is a consequence of the speed limit and the spot. A faster scan head, thicker layers or a
  larger spot would use more power. Those cases (`process_stages.py`) were not saved by the first run.
- The spot is computed from the laser's M², the beam diameter at the scan head and the f = 254.4 mm lens. M² is a
  maker's figure for most units and an assumption for some (`laser_M2_basis`).
