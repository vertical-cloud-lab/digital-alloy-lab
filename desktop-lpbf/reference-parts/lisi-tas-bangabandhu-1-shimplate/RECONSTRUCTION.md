# Bangabandhu-1 shimplate (Thales Alenia Space / LISI Aerospace AM, LPBF AlSi7Mg0.6, 2017): truss shape from one photo, scale from the foot holes: reconstruction

'Shimplate' on Bangabandhu-1 (Thales Alenia Space, launched 2017): a small truss stand that sets a unit at the right height and angle on a spacecraft panel. Printed in AlSi7Mg0.6 by LISI Aerospace AM (S1).

Catalog row `lisi-tas-bangabandhu-1-shimplate` in [`../catalog.md`](../catalog.md). Process LPBF (LISI Aerospace Additive Manufacturing), material F357. **Fidelity D**: only one small photo (S1 Fig. 1) is public; the truss layout follows it, but the scale rests on reading the foot holes as M5 clearance (+-30 %) and the depth and top interface are guesses.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`lisi-tas-bangabandhu-1-shimplate.step`](lisi-tas-bangabandhu-1-shimplate.step), [`lisi-tas-bangabandhu-1-shimplate.stl`](lisi-tas-bangabandhu-1-shimplate.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Additive manufacturing of Scalmalloy satellite parts (EUCASS 2019, DOI 10.13009/EUCASS2019-677)](https://www.eucass.eu/doi/EUCASS2019-0677.pdf) (CNES, Thales Alenia Space France, LISI Aerospace Additive Manufacturing, 2019) | copyrighted (authors), cited only (photo kept in the private cache) | Fig. 1 (right): photo of the Bangabandhu shimplate, in orbit since 2017, among Thales Alenia Space aluminum LBM flight models (AlSi7Mg0.6) |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. S1's Fig. 1 has one photo of the part (about 140 x 120 px), seen obliquely from above.
2. The foot holes (about 7 px) are read as M5 clearance holes, giving about 0.8 mm per pixel and roughly 96 mm
   between the outer posts; heights are read off the photo at the same scale; depth is a guess.
3. The truss is drawn as struts: posts from teardrop feet to a middle frame, a top frame that runs level for about
   two thirds of the length and then slopes down to the far posts, X bracing on top, and V diagonals in each
   side. Round bosses with M4 holes stand in for the top interface.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `px` | 0.8 mm/px | S1 Fig. 1 photo: the foot holes (about 7 px) read as M5 clearance, 5.5 mm (est.) | +-30 % |
| `post_x` | 96 mm | S1 photo: about 120 px between the outer posts, x 0.8 mm/px | +-30 % |
| `post_y` | 64 mm | est.: depth, about 2/3 of the length as foreshortened in the photo | +-40 % |
| `mid_z` | 45 mm | S1 photo: middle frame about 55 px above the feet (est.) | +-30 % |
| `top_z` | 80 mm | S1 photo: top frame about 100 px above the feet (est.) | +-30 % |
| `top_len` | 68 mm | S1 photo: top chord about 2/3 of the middle chord; the far end slopes down (est.) | +-30 % |
| `post_r` | 2.5 mm | S1 photo: posts about 6 px wide (est.) | +-1 mm |
| `strut_r` | 1.8 mm | S1 photo: struts about 4-5 px wide (est.) | +-0.8 mm |
| `foot_r` | 6 mm | S1 photo: round end of the teardrop feet about 15 px wide (est.) | +-2 mm |
| `foot_t` | 3 mm | est. | +-1 mm |
| `foot_off` | 10 mm | S1 photo: hole set out from the post root on a tapering tongue (est.) | +-4 mm |
| `hole` | 5.5 mm | est.: M5 clearance (this sets the scale) | +-1 mm |
| `boss_r` | 5.5 mm | est.: round interface bosses at the top corners (the photo shows round nodes there) | +-2 mm |
| `boss_h` | 6 mm | est. | +-2 mm |
| `tap` | 3.3 mm | est.: M4 tap drill in each top boss, 5 mm deep | +-0.5 mm |

## What the evidence pins down

- a strut-truss table: top frame sloping down at one end, middle frame, vertical posts and diagonals to teardrop feet with one hole each (S1 Fig. 1)
- AlSi7Mg0.6, LISI AM for TAS, in orbit on Bangabandhu-1 since 2017 (S1)

## Still guessed

- all dimensions (one scale reading)
- what the top frame carries and how it is attached
- **Plausible, not from evidence:** overall size (scale from the foot holes)
- **Plausible, not from evidence:** depth (foreshortened in the photo)
- **Plausible, not from evidence:** top interface: four bosses with M4 holes
- **Plausible, not from evidence:** a fourth foot and the hidden far-side struts

## Model and FT-1

- Bounding box 124.7 × 87.1 × 83.0 mm, volume 25.1 cm³ (67.3 g in F357 by handbook density; 67.1 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.181x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.133 (up axis z, height 83.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.181 (up axis z, height 83.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.145 (up axis y, height 87.07 mm)
- Fine features: smallest channel/hole 0.596 mm at 0.181 scale: near FT-1's resolution (< 0.8 mm, est.)
- Full-size section that fits: the whole part scaled to fit, or one foot with its post and diagonals full size (about 30 x 25 x 11 mm on the T3 plate)

## Printing it on FT-1

About 125 x 87 x 83 mm, so it does not fit FT-1 full size. Its slender struts (3.6 mm) would be under 0.5 mm at
the scale needed to fit, below what a 76 um spot prints well; a full-size foot-and-post section fits the T3 plate.
AlSi7Mg0.6 is close to FT-1's AlSi10Mg.
