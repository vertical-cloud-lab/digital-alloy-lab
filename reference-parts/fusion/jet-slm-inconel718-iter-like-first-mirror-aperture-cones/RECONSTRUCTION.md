# JET ITER-like first mirror test: multi-cone aperture block (SLM Inconel 718): reconstruction

Thin-walled funnels in front of first-mirror samples that reproduced ITER's diagnostic aperture geometry in JET's Be/W wall.

Catalog row `jet-slm-inconel718-iter-like-first-mirror-aperture-cones` in [`../catalog.md`](../catalog.md). Process LPBF, material IN718. **Fidelity C**: The layout (a plate with two trapezoidal funnels and an orifice cone) and the shapes are taken from S1's labeled CAD (fig. 1) and in-vessel photo (fig. 4), scaled against the stated 13-15 cm recess of the mirrors (S2); the 3 mm wall is stated (S1). Mouth, throat and plate sizes are scaled or estimated, and funnel B is not visible in the figures.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `jet-slm-inconel718-iter-like-first-mirror-aperture-cones.step` and `jet-slm-inconel718-iter-like-first-mirror-aperture-cones.stl` (in the [`reference-parts-fusion` release zip](../README.md#files), not committed), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Engineering design and analysis of an ITER-like first mirror test assembly on JET (EUROfusion pre-print NJOC-CP(16) 15442; SOFT 2016, Fusion Engineering and Design, 2017)](https://scipub.euro-fusion.org/wp-content/uploads/eurofusion/NJOCCP16_15442_submitted.pdf) (CCFE (now UKAEA) with the ITER Organization and partner universities, 2016) | EUROfusion open pre-print; journal version https://doi.org/10.1016/j.fusengdes.2016.12.016 | fig. 1: exploded CAD (base plate, support, mirror housing, multi-cone apertures in Inconel 718; 8.75 kg); fig. 4: the assembly in JET; text: cone walls no thinner than 3 mm (peak near 1000 C at 300 kW/m2 for 20 s), SLM on an M270 machine (270 x 270 mm table, about 30 um layers), cones chosen for SLM because they could not be machined; tensile, fatigue, outgassing and porosity qualification |
| S2 | [First mirror erosion-deposition studies in JET using an ITER-like mirror test assembly (Nuclear Fusion 61 (2021) 046022)](https://doi.org/10.1088/1741-4326/abdb92) (KTH with JET contributors (EUROfusion), 2021-03) | CC BY | three apertures (A and B trapezoidal, C a simple orifice) in front of six Mo mirrors; mirrors 13-15 cm behind the assembly's front edge; exposure through ILW-3 (4416 pulses, 23.4 h of plasma) |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

A 6 mm plate, 100 x 160 mm; funnel A is a ruled loft from a 10 x 5 mm throat to a 100/60 x 60 mm trapezoidal mouth 130 mm along an axis tilted 35 degrees up; B is a smaller trapezoid tilted 35 degrees toroidally; C is a half cone from a 10 mm orifice to a 70 mm half-disk mouth, tilted 35 degrees down and closed by a flat wall on its upper side, as in the photo. Each funnel is the difference of an outer and an inner loft (3 mm walls), and its throat is cut through the plate.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `wall` | 3 mm | S1: cone walls cannot be thinner than 3 mm (peak temperature near 1000 C) | +-0 (stated minimum) |
| `recess` | 140 mm | S2: mirrors 13-15 cm behind the assembly's front edge; the funnels reach about this far in front of the plate | +-10 |
| `plate_w` | 100 mm | scaled from S1 figs. 1 and 4: back plate about as wide as the mirror housing | +-20 |
| `plate_h` | 160 mm | scaled from S1 figs. 1 and 4 against the 140 mm recess | +-30 |
| `plate_t` | 6 mm | est.: back plate bolted to the mirror housing, at least the 3 mm wall | +-3 |
| `tilt` | 35 deg | est.: funnel axes tilted from the plate normal (A up, B toroidally, C down), from S1 fig. 1 | +-10 |
| `a_len` | 130 mm | scaled: funnel A's length along its axis, so its front edge is about 125 mm in front of the plate (S2's recess less the housing) | +-25 |
| `a_long` | 100 mm | scaled from S1 fig. 4: long side of A's trapezoidal mouth | +-30 |
| `a_short` | 60 mm | scaled from S1 fig. 4: short side of A's mouth | +-20 |
| `a_h` | 60 mm | scaled from S1 fig. 1: A's mouth height | +-20 |
| `b_len` | 100 mm | est.: funnel B (not visible in S1's figures), smaller than A | +-30 |
| `b_long` | 60 mm | est. | +-20 |
| `b_short` | 36 mm | est. | +-15 |
| `b_h` | 40 mm | est. | +-15 |
| `c_len` | 100 mm | scaled from S1 figs. 1 and 4: the lower cone | +-25 |
| `c_dia` | 70 mm | scaled from S1 figs. 1 and 4: the lower cone's mouth (a half-disk in the photo) | +-20 |
| `throat_w` | 10 mm | est.: pinhole size not stated (S1 says only that it is ITER-relevant) | +-5 |
| `throat_h` | 5 mm | est. | +-3 |
| `throat_dia` | 10 mm | est.: orifice C | +-5 |
| `bolt` | 6.6 mm | est.: four clearance holes for M6 screws into the mirror housing | +-1 |

## What the evidence pins down

- one SLM Inconel 718 piece carrying three apertures: two trapezoidal (A up, B toroidal) and one simple orifice (C, down), in front of six Mo mirrors (S1, S2)
- walls no thinner than 3 mm, near 1000 C at the 300 kW/m2, 20 s design load (S1)
- mirrors 13-15 cm behind the assembly's front edge (S2)
- no cooling: the block radiates to the 200 C vessel (S1)

## Still guessed

- every outer size (scaled from figures, +-20-30 %)
- the throat (pinhole) sizes
- how the funnels meet the plate
- the mirror housing and holders behind the plate (not part of this piece)
- **Plausible, not from evidence:** funnel B's size and direction (S2 says only that it is trapezoidal and looks toward the outer poloidal limiter)
- **Plausible, not from evidence:** the throat sizes (pinholes 10 x 5 mm and 10 mm)
- **Plausible, not from evidence:** funnel C drawn as a half cone closed by a flat wall, as the photo suggests
- **Plausible, not from evidence:** the 35-degree axis tilts
- **Plausible, not from evidence:** the four bolt holes

## Model and FT-1

- Bounding box 131.4 × 137.4 × 280.0 mm, volume 227.0 cm³ (1859.1 g in IN718 by handbook density; 606.1 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.114x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.0837 (up axis x, height 131.42 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.114 (up axis x, height 131.42 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.0739 (up axis y, height 137.39 mm)
- Fine features: smallest wall 0.342 mm at 0.114 scale: near FT-1's resolution (< 0.4 mm, est.); smallest channel/hole 0.571 mm at 0.114 scale: near FT-1's resolution (< 0.8 mm, est.)
- Full-size section that fits: an 11 mm slab through funnel A's axis (108 x 47 mm): plate, throat and both 3 mm walls

## Printing it on FT-1

About 130 x 140 x 280 mm, so it does not fit FT-1 whole, and FT-1's 11-15 mm build height rules out printing a funnel upright. An 11 mm slab through funnel A's axis, trimmed to 108 x 47 mm and laid flat on T3, holds the plate, the throat and the first 100 mm of the funnel's two 3 mm walls diverging at the drawn angle. The original is SLM Inconel 718; FT-1 would print it in 316L or AlSi10Mg.
