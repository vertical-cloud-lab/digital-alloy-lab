# SLM tungsten parallel-hole gamma-camera collimator, 1380 hexagonal holes (Wolfmet for the Royal Marsden / ICR; 55 x 55 x 10 mm, small-animal Tc-99m imaging): reconstruction

A parallel-hole collimator for a gamma camera: the tungsten septa absorb any 140 keV Tc-99m photon not traveling nearly along a hole, so the detector sees a projection of the activity. Printed by Wolfmet for the Royal Marsden and ICR to test whether SLM tungsten can replace cast lead for small, bespoke collimators (small-animal planar imaging and molecular-radiotherapy dosimetry).

Catalog row `wolfmet-icr-slm-tungsten-hexagonal-parallel-hole-collimator` in [`../catalog.md`](../catalog.md). Process SLM (LPBF), material W. **Fidelity B**: the outer size (55 x 55 mm), thickness (10 mm), hole count (1380), hole size (1.3 mm hexagonal) and nominal septum (0.2 mm) are all stated in S1's Methods. Derived, not stated: the 1.5 mm pitch, the layout of 40 columns of 35 and 34 holes (the only hexagonal array at that pitch that gives 1380 holes inside 55 mm), and so the 1.35-1.4 mm solid rim. Assumed: 1.3 mm is across the flats. S1's photo (fig. 3b) agrees: a square block with the hole field running to a thin rim.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`wolfmet-icr-slm-tungsten-hexagonal-parallel-hole-collimator.step`](wolfmet-icr-slm-tungsten-hexagonal-parallel-hole-collimator.step), [`wolfmet-icr-slm-tungsten-hexagonal-parallel-hole-collimator.stl`](wolfmet-icr-slm-tungsten-hexagonal-parallel-hole-collimator.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Characterisation of the attenuation properties of 3D-printed tungsten for use in gamma camera collimation (EJNMMI Physics 6:1)](https://doi.org/10.1186/s40658-018-0238-3) (Gear JI, Taprogge J, White O, Flux GD, 2019-01-07) | CC BY 4.0 (cited only; no figure reproduced) | Methods: 'The 10-mm-thick collimator measured 55 x 55 mm and comprised 1380 1.3 mm hexagonal parallel holes with nominal septal thickness of 0.2 mm'; printed by Wolfmet (M&I Materials) on an EOS M280, 370 W, 80 um spot, 30 um layers, rotated scan with a contour pass (strategy D). Fig. 3b photo of the collimator (square block, hole field to within a thin solid rim). Monte Carlo match: 80 % density, septa +10 % |
| S2 | [21 CFR 892.1100 Scintillation (gamma) camera](https://www.ecfr.gov/current/title-21/section-892.1100) (eCFR / US FDA, 2025) | US-gov public domain | classification of the camera the collimator belongs to (Class I) |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. S1 states the collimator: 55 x 55 mm, 10 mm thick, 1380 hexagonal parallel holes of 1.3 mm with 0.2 mm septa.
   The hole size is taken across the flats, so the pitch is 1.5 mm and the columns are 1.30 mm apart.
2. The stated 1380 holes fix the layout: 40 columns holding 35 and 34 holes in turn is the only hexagonal array at
   the 1.5 mm pitch that gives exactly 1380 holes inside the 55 mm square. It fills 52.2 x 52.3 mm, leaving a solid
   rim of about 1.4 mm, which matches the thin rim in S1's fig. 3b photo.
3. The model is one sketch (the 55 mm square minus 1380 hexagons) extruded 10 mm, hole for hole, at full size.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `outer` | 55 mm | S1 Methods (stated): 55 x 55 mm | +-0.3 mm (est.: S1 found printed disks 20 % over nominal thickness on average; outer size not measured) |
| `thickness` | 10 mm | S1 Methods (stated): 10 mm thick (hole length) | +-0.3 mm |
| `hole_ff` | 1.3 mm | S1 Methods (stated): 1.3 mm hexagonal holes; taken as across flats, the usual way collimator hole size is quoted (SIMIND, maker data sheets) — if 1.3 mm were across corners the pitch would be 1.33 mm and 1380 holes would leave a 4.6 mm rim, which S1 fig. 3b does not show | +-0.05 mm |
| `septum` | 0.2 mm | S1 Methods (stated): nominal septal thickness 0.2 mm | +0.02 mm (S1's Monte Carlo match used 0.22 mm, i.e. +10 %) |
| `n_holes` | 1380 holes | S1 Methods (stated): 1380 holes | exact |
| `pitch` | 1.5 mm | derived: hole across flats + septum (1.3 + 0.2 mm), center to center across the flats | +-0.02 mm |
| `n_columns` | 40 columns | derived: a hexagonal array of 40 columns holding 35 and 34 holes in turn gives exactly the stated 1380 holes and fills 52.2 x 52.3 mm of the 55 mm square; no other column count at the 1.5 mm pitch gives 1380 inside 55 mm | exact if the field is a full hex array |
| `holes_long_col` | 35 holes | derived (see n_columns) | exact |

## What the evidence pins down

- a 55 x 55 x 10 mm tungsten block with 1380 parallel hexagonal holes 1.3 mm across and 0.2 mm septa, i.e. about 67 % open area and a hole length-to-size ratio of 7.7 (S1)
- the build: EOS M280, 370 W, 80 um spot, 30 um layers, rotated hatch plus a contour pass (S1)
- the as-built behavior: Monte Carlo matched 80 % density and 0.22 mm septa (S1)

## Still guessed

- whether 1.3 mm is across flats (assumed) or across corners
- the exact hole-field layout and rim width (derived from the hole count, not stated)
- the build orientation (S1 printed its test disks with the thin section in the septa's plane, which suggests holes vertical) and any supports or base removed after printing
- **Plausible, not from evidence:** the orientation of the hexagons (flats facing along one edge of the square)
- **Plausible, not from evidence:** a plain rim with square corners: no chamfers, mounting holes or engraving drawn (none are visible in S1 fig. 3b at its resolution)

## Model and FT-1

- Bounding box 55.0 × 55.0 × 10.0 mm, volume 10.1 cm³ (194.0 g in W by handbook density; 26.8 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.855x on T3 (112 x 51 mm, 11 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.855 (up axis z, height 10.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.46 (up axis z, height 10.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.273 (up axis x, height 55.0 mm)
- Fine features: smallest wall 0.2 mm full size: near FT-1's resolution (< 0.4 mm, est.); smallest wall 0.171 mm at 0.855 scale: BELOW FT-1's resolution (< 0.2 mm, est.)
- Full-size section that fits: a 55 x 40 mm strip of the collimator at its full 10 mm height (about 1000 holes) on the T3 plate, or a 25 x 25 mm corner on the D40 plate

## Printing it on FT-1

At 55 x 55 x 10 mm the whole collimator does not fit FT-1's beds (it is wider than the T3 plate's 47 mm depth and the
D40 plate's 35.8 mm circle), but its full 10 mm height fits under the T3 plate's 11 mm. Print a full-height strip
55 x 40 mm (or a 25 x 25 mm corner on the D40 plate) holes vertical, as S1's builder did, so every septum is a
vertical wall with no overhang. The 0.2 mm septa sit right at FT-1's 'below resolution' line (0.20 mm, est.) with
its 76 um spot, so this is a hard but honest test: S1's own print came out at about 0.22 mm and 80 % effective
density. The 1.3 mm hexagonal holes are open channels 10 mm long and clear of powder easily. Tungsten is the real
material; in 316L or 17-4PH the part is a geometry test only (no useful attenuation).
