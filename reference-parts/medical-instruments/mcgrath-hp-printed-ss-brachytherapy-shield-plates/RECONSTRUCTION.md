# HP binder-jet 316L brachytherapy shielding plates, 54.4 x 54.3 mm, 1-5 mm thick (McGrath et al.; five plates shown): reconstruction

Flat stainless-steel plates that test how much a printed metal layer shields tissue behind a gynecologic brachytherapy applicator (Ir-192): 1 mm absorbs about 8 % and 5 mm about 21-26 % of the dose, which S1 judges modest compared with the effort of a personalized applicator.

Catalog row `mcgrath-hp-printed-ss-brachytherapy-shield-plates` in [`../catalog.md`](../catalog.md). Process binder jet, material 316L. **Fidelity B**: the footprint (54.4 x 54.3 mm) and thickness range (1-5 mm) are stated in S1's Methods, with the 1, 2, 3 and 5 mm plates named in the text and photo. The 4 mm plate is inferred from the range. The plates are plain flat rectangles in S1's photo, so no features are guessed beyond sharp corners.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`mcgrath-hp-printed-ss-brachytherapy-shield-plates.step`](mcgrath-hp-printed-ss-brachytherapy-shield-plates.step), [`mcgrath-hp-printed-ss-brachytherapy-shield-plates.stl`](mcgrath-hp-printed-ss-brachytherapy-shield-plates.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Characterization of novel 3D-printed metal shielding for brachytherapy applicators (J Appl Clin Med Phys 26(1))](https://doi.org/10.1002/acm2.14541) (McGrath, Chytyk-Praznik, Cherpak, 2024) | CC BY 4.0 (cited only; no figure reproduced) | Methods: samples from Hewlett Packard (binder-jet 316L, material file SS_AISI316L 7.02 g/cm3 in the Monte Carlo model) at 1, 2 and 3 mm (photo, fig. 1) plus a 5 mm sample; footprint 54.4 +/- 0.2 x 54.3 +/- 0.2 mm; density 6.7-7.9 g/cm3; the 5 x 5 x 0.5 cm piece weighed 116 g; phantom pocket 5.5 x 5.5 cm, 5 mm deep |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. S1 states the footprint (54.4 x 54.3 mm) and the thicknesses (1-5 mm; 1, 2, 3 mm in fig. 1, 5 mm in the phantom).
2. Each plate is a box of that footprint and thickness; five are placed in a row 6 mm apart for display.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `length` | 54.4 mm | S1 Methods (stated): 54.4 +/- 0.2 mm | +-0.2 mm |
| `width` | 54.3 mm | S1 Methods (stated): 54.3 +/- 0.2 mm | +-0.2 mm |
| `t1` | 1 mm | S1 Methods (stated): 1 mm sample | +-0.1 mm (est.: sintered-part tolerance) |
| `t2` | 2 mm | S1 Methods (stated): 2 mm sample | +-0.1 mm (est.) |
| `t3` | 3 mm | S1 Methods (stated): 3 mm sample | +-0.1 mm (est.) |
| `t4` | 4 mm | S1 Methods (stated): thicknesses 1-5 mm were measured; the 4 mm plate is inferred from the range | +-0.1 mm (est.) |
| `t5` | 5 mm | S1 Methods (stated): 5 mm sample | +-0.1 mm (est.) |
| `gap` | 6 mm | layout choice: spacing between plates in the model (the plates are separate parts) | model choice |

## What the evidence pins down

- flat 54.4 x 54.3 mm plates at 1, 2, 3 and 5 mm of 316L, about 7 g/cm3 (S1)
- the density range 6.7-7.9 g/cm3 of the sintered plates (S1); the paper's quoted 116 g for the 5 mm piece implies about 9 g/cm3 if its footprint is exactly 5 x 5 cm, so that mass is not used

## Still guessed

- corner radii and edge finish
- any surface marking or build orientation
- **Plausible, not from evidence:** sharp edges and corners (no chamfer drawn)
- **Plausible, not from evidence:** a 4 mm plate (S1 states the 1-5 mm range)

## Model and FT-1

- Bounding box 296.0 × 54.3 × 5.0 mm, volume 44.3 cm³ (352.3 g in 316L by handbook density; 118.3 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.365x on T3 (112 x 51 mm, 11 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.365 (up axis z, height 5.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.121 (up axis y, height 54.3 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.0703 (up axis y, height 54.3 mm)
- Fine features: smallest wall 0.365 mm at 0.365 scale: near FT-1's resolution (< 0.4 mm, est.)
- Full-size section that fits: a 47 x 47 mm cut of the 5 mm plate (or the 1-3 mm plates) lying flat on the T3 plate

## Printing it on FT-1

At 54.4 x 54.3 mm a plate is wider than the T3 plate's 47 mm depth and the D40 plate's circle. Print a 47 x 47 mm cut
of the 1, 2, 3 or 5 mm plate lying flat; all thicknesses are within FT-1's 11 mm height, and walls are far above
its 0.4 mm line. S1's plates were binder-jet sintered 316L, FT-1's own LPBF 316L is dense (8.0 g/cm3).
