# Mooring bollard, WAAM steel, Port of Rotterdam (RAMLAB, first six installed July 2021): reconstruction

A quay bollard: the steel post on the quay edge that vessels' mooring lines are made fast to. It carries the line pull, sideways and upward, into the quay through its base plate and anchor bolts. These moor vessels for a marine contractor at the new Sleepboothaven quay (S1).

Catalog row `port-of-rotterdam-ramlab-waam-steel-mooring-bollards` in [`../catalog.md`](../catalog.md). Process Wire arc additive manufacturing (WAAM): robotic welding of layers deposited on top of each other (S1), material Low-carbon steel. **Fidelity D**: the press photo (S2) shows the base plate, its four corner holes and the column at an oblique angle, with gloved hands as the only scale (no stated dimension), and the head is hidden under a protective wrap; so the size and the head are estimates for a small quay bollard, and only the proportions come from the photo.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `port-of-rotterdam-ramlab-waam-steel-mooring-bollards.step` and `port-of-rotterdam-ramlab-waam-steel-mooring-bollards.stl` (in the [release zip](../README.md#cad-files-step-and-stl); `build.py` regenerates them), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [World premiere: first series of 3D-printed bollards in Rotterdam harbour (Port of Rotterdam Authority release)](https://www.hellenicshippingnews.com/world-premiere-first-series-of-3d-printed-bollards-in-rotterdam-harbour/) (Hellenic Shipping News, 2021-07-11) | copyrighted, cited only | the series, WAAM ('robotic welding of layers deposited on top of each other'), external tests at least equal to cast steel, the quay; no dimensions |
| S2 | [First 3D-printed bollards installed at Rotterdam as technology trial](https://maritime-executive.com/article/first-3d-printed-bollards-installed-at-rotterdam-as-technology-trial) (The Maritime Executive, 2021-07-12) | copyrighted, cited only (photo: Port of Rotterdam Authority) | the press photo (643 x 361 px) of a bollard being set on the quay by two workers: the square black base plate with four corner holes, the round column with a fillet at its foot, the head under a white protective wrap; first six of a series of twelve |
| S3 | [Rotterdam port installs 3D printed bollards](https://3dprinting.com/metal/rotterdam-port-installs-bollards/) (3DPrinting.com, 2021-07-12) | copyrighted, cited only | the same project and photo; gives the series as eleven |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

S2's photo was read in a 3x crop. The gloved hand on the head (about 95 mm across the knuckles, about 47 px) gives about 2.0 mm/px at the column, so the column is about 185 mm across; the plate, holes and column height are scaled from it as ratios. The camera looks down only about 18 degrees, so heights are nearly true. The head is hidden under a white protective wrap about 1.5 column diameters across, so it is modeled as the mushroom head of a typical small quay bollard. The column is hollow and open through the plate, as a cast bollard's is for concrete fill (est.).

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `col_d` | 185 mm | S2 photo: column about 91 px across at about 2.0 mm/px (glove as scale) | +-40 mm |
| `col_h` | 170 mm | S2 photo: about 75 px of column show between the plate and the wrapped head, and the wrap hides its top | +-40 mm |
| `plate` | 450 mm | S2 photo: the plate's right-hand edge, the least foreshortened, is about 2.3 column diameters long, about 2.4 allowing for its angle | +-80 mm |
| `plate_t` | 30 mm | S2 photo: the plate's side face is about 10-15 px tall at the near corner | +-10 mm |
| `hole_d` | 50 mm | S2 photo: the corner holes are about a quarter of the column's width across (long axis of the right-hand hole's ellipse); fits anchor bolts of about M42 (est.) | +-15 mm |
| `hole_in` | 60 mm | S2 photo: hole centers a little more than a hole diameter in from both edges | +-20 mm |
| `head_d` | 280 mm | S2 photo: the white wrap over the head is about 1.5 column diameters across; the head inside it is assumed to fill it | +-50 mm |
| `head_h` | 70 mm | est.: mushroom head of a small quay bollard, about 0.4 of the column diameter thick; the wrap is about 25-35 px thick at its front edge | +-25 mm |
| `head_r` | 20 mm | est.: rounded head edge, so mooring lines are not cut | +-10 mm |
| `dome` | 10 mm | est.: shallow crown on the head (sheds water) | +-10 mm |
| `foot_r` | 15 mm | S2 photo: a fillet ring at the column foot, about 6-8 px tall | +-5 mm |
| `neck_r` | 12 mm | est.: radius under the head, where the line bears | +-6 mm |
| `wall` | 20 mm | est.: hollow column, as cast bollards are (filled with concrete on site) and as WAAM builds walls; not visible | +-10 mm |

## What the evidence pins down

- a square base plate with four corner bolt holes, a round column with a fillet at its foot, and a head wider than the column (S2 photo)
- WAAM steel, installed on a working quay, tested against cast steel (S1)

## Still guessed

- absolute size (from the glove width)
- head shape
- whether the plate is printed or a cut plate the column is printed onto
- the wall and the inside
- steel grade and load rating
- **Plausible, not from evidence:** a mushroom head 280 mm across and 70 mm thick (hidden under the wrap in S2)
- **Plausible, not from evidence:** a hollow column with a 20 mm wall, open through the plate for concrete fill (not visible)
- **Plausible, not from evidence:** low-carbon steel (S1 says only 'steel'; WAAM steel wire of the ER70S-6 class is typical, est.)

## Model and FT-1

- Bounding box 450.0 × 450.0 × 280.0 mm, volume 11379.2 cm³ (89327.1 g in Low-carbon steel by handbook density; 30382.6 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.0536x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.0393 (up axis z, height 280.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.0536 (up axis z, height 280.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.0333 (up axis x, height 450.0 mm)
- Fine features: none flagged
- Full-size section that fits: a vertical slab through the head, the column wall and the plate at about 0.25x (108 x 47 mm on T3, 11 mm thick), to show the wall and the fillets

## Printing it on FT-1

About 450 x 450 x 250 mm: far larger than FT-1's beds, and a WAAM part with a few-millimeter bead. FT-1 could only show a scaled section, or test the alloy (a mild steel or a weathering steel) on coupons.

## Notes

No dimension, mass, steel grade or load rating is published. The bollard shape is a copy of the cast one, to be redesigned for AM later (S1 notes). The sources disagree on the series size: twelve (S1, S2) or eleven (S3). Port equipment, in scope as ship-handling equipment. Photo credit: Port of Rotterdam Authority.
