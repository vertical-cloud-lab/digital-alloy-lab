# Mooring bollard, WAAM steel, Port of Rotterdam (RAMLAB, first six installed July 2021): reconstruction

A quay bollard: the steel post on the quay edge that vessels' mooring lines are made fast to. It carries the line pull, sideways and upward, into the quay through its base plate and anchor bolts. These moor vessels for a marine contractor at the new Sleepboothaven quay (S1).

Catalog row `port-of-rotterdam-ramlab-waam-steel-mooring-bollards` in [`../catalog.md`](../catalog.md). Process Wire arc additive manufacturing (WAAM): robotic welding of layers deposited on top of each other (S1), material Low-carbon steel. **Fidelity C**: the column, plate, holes and foot fillet are scaled from the press photo (S2) at about 4.0 mm/px, a scale taken from the 90 mm yellow lifting sling, a work glove and a hard hat that agree to about 15 % (+-20 % overall); the head is hidden under a protective wrap, so its shape and thickness, and the wall, are estimates.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `port-of-rotterdam-ramlab-waam-steel-mooring-bollards.step` and `port-of-rotterdam-ramlab-waam-steel-mooring-bollards.stl` (in the [release zip](../README.md#cad-files-step-and-stl); `build.py` regenerates them), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [World premiere: first series of 3D-printed bollards in Rotterdam harbour (Port of Rotterdam Authority release)](https://www.hellenicshippingnews.com/world-premiere-first-series-of-3d-printed-bollards-in-rotterdam-harbour/) (Hellenic Shipping News, 2021-07-11) | copyrighted, cited only | the series, WAAM ('robotic welding of layers deposited on top of each other'), external tests at least equal to cast steel, the quay; no dimensions |
| S2 | [First 3D-printed bollards installed at Rotterdam as technology trial](https://maritime-executive.com/article/first-3d-printed-bollards-installed-at-rotterdam-as-technology-trial) (The Maritime Executive, 2021-07-12) | copyrighted, cited only (photo: Port of Rotterdam Authority) | the press photo (643 x 361 px) of a bollard being set on the quay by two workers: the square black base plate with four corner holes, the round column with a fillet at its foot, the head under a white protective wrap; first six of a series of twelve; scale from the yellow 90 mm sling, a work glove and a hard hat in the picture |
| S3 | [Rotterdam port installs 3D printed bollards](https://3dprinting.com/metal/rotterdam-port-installs-bollards/) (3DPrinting.com, 2021-07-12) | copyrighted, cited only | the same project and photo; gives the series as eleven |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

S2's photo was read in a 4x crop. Scale: the yellow flat sling (20 px, a 3 t sling is 90 mm: 4.5 mm/px), the gray work glove on the right hand (57 px, about 230 mm long: 4.0 mm/px) and the right worker's hard hat (61 px, about 270 mm: 4.4 mm/px) give about 4.0 mm/px at the column, so the column is about 360 mm across; the plate (2.4 column diameters, about 850 mm), the holes (about 120 mm) and the column height (about 300 mm) are scaled from it. An earlier version read the glove as 47 px across at 95 mm (2.0 mm/px), which the sling and hard hat contradict. The camera looks down only about 18 degrees, so heights are nearly true. The head is hidden under a white protective wrap about 1.5 column diameters across, so it is modeled as the mushroom head of a typical quay bollard. The column is hollow and open through the plate, as a cast bollard's is for concrete fill (est.).

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `col_d` | 360 mm | S2 photo: column about 91 px across at about 4.0 mm/px (sling, glove and hard hat as scale) | +-70 mm |
| `col_h` | 300 mm | S2 photo: about 75 px of column show between the plate and the wrapped head at 4.0 mm/px; the wrap hides its top | +-60 mm |
| `plate` | 850 mm | S2 photo: the plate's front edge is about 213 px (2.4 column diameters), 4.0 mm/px | +-150 mm |
| `plate_t` | 40 mm | S2 photo: the plate's side face is about 10 px tall at the near corner, 4.0 mm/px | +-12 mm |
| `hole_d` | 120 mm | S2 photo: the right-hand corner hole's long axis is about 30 px at 4.0 mm/px (a third of the column's width); a very large hole, so it may be a sleeve or pocket rather than a bolt hole | +-30 mm |
| `hole_in` | 140 mm | S2 photo: hole centers a little more than a hole diameter in from both edges | +-35 mm |
| `head_d` | 540 mm | S2 photo: the white wrap over the head is about 1.5 column diameters across (about 142 px); the head inside it is assumed to fill it | +-90 mm |
| `head_h` | 100 mm | est.: mushroom head of a quay bollard; the wrap is about 30 px (120 mm) thick at its front edge and includes padding | +-35 mm |
| `head_r` | 30 mm | est.: rounded head edge, so mooring lines are not cut | +-12 mm |
| `dome` | 15 mm | est.: shallow crown on the head (sheds water) | +-12 mm |
| `foot_r` | 28 mm | S2 photo: a fillet ring at the column foot, about 7 px tall at 4.0 mm/px | +-10 mm |
| `neck_r` | 20 mm | est.: radius under the head, where the line bears | +-8 mm |
| `wall` | 30 mm | est.: hollow column, as cast bollards are (filled with concrete on site) and as WAAM builds walls; not visible | +-12 mm |

## What the evidence pins down

- a square base plate with four corner bolt holes, a round column with a fillet at its foot, and a head wider than the column (S2 photo)
- WAAM steel, installed on a working quay, tested against cast steel (S1)

## Still guessed

- absolute size to +-20 % (sling, glove and hard hat as scale)
- head shape
- whether the plate is printed or a cut plate the column is printed onto
- the wall and the inside
- steel grade and load rating
- **Plausible, not from evidence:** a mushroom head about 540 mm across and 100 mm thick (hidden under the wrap in S2)
- **Plausible, not from evidence:** a hollow column with a 30 mm wall, open through the plate for concrete fill (not visible)
- **Plausible, not from evidence:** low-carbon steel (S1 says only 'steel'; WAAM steel wire of the ER70S-6 class is typical, est.)

## Model and FT-1

- Bounding box 850.0 × 850.0 × 455.0 mm, volume 56803.8 cm³ (445910.1 g in Low-carbon steel by handbook density; 151666.3 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.0298x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.0242 (up axis z, height 455.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.0298 (up axis z, height 455.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.0176 (up axis x, height 850.0 mm)
- Fine features: none flagged
- Full-size section that fits: a vertical slab through the head, the column wall and the plate at about 0.12x (108 x 47 mm on T3, 11 mm thick), to show the wall and the fillets

## Printing it on FT-1

About 850 x 850 x 400 mm: far larger than FT-1's beds, and a WAAM part with a few-millimeter bead. FT-1 could only show a scaled section, or test the alloy (a mild steel or a weathering steel) on coupons.

## Notes

No dimension, mass, steel grade or load rating is published. The bollard shape is a copy of the cast one, to be redesigned for AM later (S1 notes). The sources disagree on the series size: twelve (S1, S2) or eleven (S3). Port equipment, in scope as ship-handling equipment. Photo credit: Port of Rotterdam Authority.
