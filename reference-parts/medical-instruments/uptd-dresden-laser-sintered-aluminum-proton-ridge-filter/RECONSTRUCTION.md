# Laser-sintered aluminum ridge filter, 24 ridges x 50 steps, for the double-scattering proton nozzle at University Proton Therapy Dresden (OncoRay / HZDR): reconstruction

The range-modulating element of a passive double-scattering nozzle: protons that cross more or less of each stepped ridge lose more or less energy, so the 150 MeV pencil beam's single Bragg peak becomes a spread-out Bragg peak about 2-3 cm wide. It replaced a rotating modulator wheel (no moving parts); tilting it from 0 to 45 degrees widens the SOBP from 19.9 to 31.9 mm. S1 found it as good as micro-machined ridge filters.

Catalog row `uptd-dresden-laser-sintered-aluminum-proton-ridge-filter` in [`../catalog.md`](../catalog.md). Process LPBF, material AlSi10Mg. **Fidelity B**: S1 states the ridged area (120 x 120 mm), the 3.0 mm base, the maximum ridge thickness (13.4 mm measured), the ridge count and width (24 x 5 mm) and the 50 steps; the step profile is digitized from S1's plot of a single ridge (fig. 2(b)). The end margins are scaled from the CT image (fig. 2(a)) and the mounting holes are estimated.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`uptd-dresden-laser-sintered-aluminum-proton-ridge-filter.step`](uptd-dresden-laser-sintered-aluminum-proton-ridge-filter.step), [`uptd-dresden-laser-sintered-aluminum-proton-ridge-filter.stl`](uptd-dresden-laser-sintered-aluminum-proton-ridge-filter.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Design and implementation of a robust and cost-effective double-scattering system at a horizontal proton beamline (JINST 11 (2016) T11001)](https://doi.org/10.1088/1748-0221/11/11/T11001) (Helmbrecht, Baumann, Enghardt, Fiedler, Krause, Luehr (OncoRay / HZDR / University Proton Therapy Dresden), 2016) | copyrighted; read in HZDR's open manuscript copy (https://www.hzdr.de/publications/Publ-23691) | sec. 2.3: 24 ridges each 5 mm wide, maximal height 13.73 mm, 50 steps per ridge with widths proportional to the Bragg-peak weights; aluminum (2.7 g/cm3) by selective laser sintering at techno-plastic (Sulzfeld); table A.3: area 120 x 120 mm2, base 3.0 mm, maximum ridge thickness 13.4 mm (measured); fig. 2(a) CT image with a 5 cm scale bar; fig. 2(b) water-equivalent thickness of a single ridge |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. S1 table A.3 gives the measured area (120 x 120 mm), base (3.0 mm) and maximum ridge thickness (13.4 mm); sec. 2.3
   gives 24 ridges, each 5 mm wide, divided in 50 steps.
2. S1 fig. 2(b) plots the water-equivalent thickness of one ridge against position (-2.5 to 2.5 mm). The red step
   curve is digitized at each of the 50 levels (0.009 mm per pixel) and scaled so the top step sits at 13.4 mm.
3. The whole cross-section (plate plus 24 stepped ridges) is one outline, extruded 120 mm along the ridges; plain
   10 mm margins (fig. 2(a), scaled from its 5 cm bar) carry four countersunk holes (est.).

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `n_ridges` | 24 - | S1 sec. 2.3 and table A.3 (stated) | exact |
| `ridge_w` | 5 mm | S1 sec. 2.3 (stated): each ridge 5 mm wide | design |
| `area` | 120 mm | S1 table A.3 (measured): 120 x 120 mm2 (= 24 x 5 mm across the ridges) | measured |
| `base` | 3 mm | S1 table A.3 (measured): thickness of base 3.0 mm | measured |
| `ridge_h` | 13.4 mm | S1 table A.3 (measured): maximum ridge thickness 13.4 mm (design 13.73 mm, sec. 2.3) | -0.33 mm vs design |
| `n_steps` | 50 - | S1 sec. 2.3 (stated): a ridge is divided in 50 steps | exact |
| `foot_half` | 2.104 mm | S1 fig. 2(b), digitized: ridge foot at +-2.10 mm, leaving 0.8 mm flat between ridges | +-0.02 mm |
| `tip_half` | 0.05 mm | S1 fig. 2(b) narrows to about 0.04 mm at the crest; floored at 0.1 mm wide here (model choice; a laser-sintered crest is rounded at about that size) | model choice |
| `margin` | 10 mm | S1 fig. 2(a), scaled from the 5 cm bar: plain margins about 10 mm wide at both ends (overall about 140 mm) | +-1 mm |
| `hole` | 3.4 mm | est.: four countersunk M3 clearance holes in the margins, as seen in S1 fig. 2(a) | +-0.5 mm |
| `hole_inset` | 6 mm | est.: S1 fig. 2(a), holes near the corners of the margins | +-2 mm |

## What the evidence pins down

- 24 ridges on a 5 mm pitch over 120 x 120 mm, 3.0 mm base, 13.4 mm maximum ridge (S1 table A.3)
- 50 steps per ridge, widths from the Bragg-peak weights, digitized from S1 fig. 2(b)
- aluminum by selective laser sintering at techno-plastic, Sulzfeld (S1 sec. 2.3)

## Still guessed

- mounting holes and margin details
- alloy (only 'aluminum' and 2.7 g/cm3 are given)
- **Plausible, not from evidence:** four countersunk M3 holes in the end margins
- **Plausible, not from evidence:** end margins about 10 mm wide (fig. 2(a))
- **Plausible, not from evidence:** aluminum alloy drawn as AlSi10Mg (S1 says aluminum at 2.7 g/cm3)
- **Plausible, not from evidence:** crest floored at 0.1 mm wide

## Model and FT-1

- Bounding box 140.0 × 120.0 × 16.4 mm, volume 105.7 cm³ (282.1 g in AlSi10Mg by handbook density; 282.1 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.392x on T3 (112 x 51 mm, 11 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.392 (up axis z, height 16.4 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.194 (up axis z, height 16.4 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.125 (up axis y, height 120.0 mm)
- Fine features: smallest wall 0.1 mm full size: BELOW FT-1's resolution (< 0.2 mm, est.); smallest wall 0.0392 mm at 0.392 scale: BELOW FT-1's resolution (< 0.2 mm, est.)
- Full-size section that fits: a 10 x 60 mm strip of two ridges, printed lying on its side on the T3 plate (10 mm tall)

## Printing it on FT-1

The filter (140 x 120 x 16.4 mm) is too big for FT-1 and its 16.4 mm height is over every bed's limit. A strip of two
ridges (10 mm across, 60 mm long, with its 3 mm base) printed lying on its side puts the 50-step profile in the build
plane, where FT-1's 76 um spot resolves steps 0.27 mm tall and down to 0.1 mm wide. It is aluminum, FT-1's first
powder, and a beam test of the strip would show any step error as a dent in the depth-dose curve.
