# Spring base for Kawasaki diesel engines (Wilhelmsen printed spare, Ti-6Al-4V): reconstruction

Spring base (flanged bushing with a slotted tube) for a Kawasaki diesel engine, printed as one piece in titanium as a spare; the slide shows the tube and bushing separately and joined (S1).

Catalog row `wilhelmsen-kawasaki-diesel-engine-spring-base` in [`../catalog.md`](../catalog.md). Process LPBF, material Ti-6Al-4V. **Fidelity C**: size stated on the slide (S1: 65 x 35 mm, Ti64, LPBF); the form (flanged bushing with a slotted tube, one piece) and the proportions of boss, flange, tube, bore and slots are scaled from the slide's own render using the stated 65 mm axial length and 35 mm flange diameter; the render's proportions disagree with the stated ratio by about 25 %, so the stated sizes win.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `wilhelmsen-kawasaki-diesel-engine-spring-base.step` and `wilhelmsen-kawasaki-diesel-engine-spring-base.stl` (in the [release zip](../README.md#cad-files-step-and-stl); `build.py` regenerates them), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Wilhelmsen, On-demand manufacturing of spare parts (NAMC 2023 slides)](https://www.sintef.no/contentassets/2b8ec8146d3c4de2a6b0ad8143aa6444/namc-2023---wilhelmsen---on-demand-manufacturing-of-spare-parts.pdf) (Wilhelmsen / SINTEF, 2023) | copyrighted, cited only | slide 8: spring base for diesel engines, Kawasaki, LPBF, Ti64, 65 x 35 mm |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

Slide 8 states 65 x 35 mm and shows the part in three small renders (about 170 x 140 px): a slotted tube, a flanged bushing, and the combined one-piece print. Scaled from the stated 65 mm (axial) and 35 mm (flange): axis Z, boss, flange, slotted tube with three slots, through bore.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `L` | 65 mm | S1 slide 8 (stated): 65 x 35 mm; 65 mm taken as the axial length of the one-piece print (the render's long axis) | +-5 mm |
| `D` | 35 mm | S1 slide 8 (stated): 35 mm taken as the flange diameter. Render check (173 x 139 px yellow image, one-piece print): flange ellipse 143 x 77 px (view angle 58 deg off the axis), axis projected 177 px /sin 58 = 208 px, so flange/length = 0.69 vs 0.54 stated (the stated size is used, the render proportions are about 25 % off) | +-20 % |
| `flange_t` | 8 mm | S1 render, scaled along the axis from the stated 65 mm: flange about 0.12 of the axial length | +-3 mm |
| `boss_l` | 20 mm | S1 render, scaled from the stated 65 mm: rear boss about 0.31 of the axial length | +-4 mm |
| `boss_d` | 24 mm | S1 render, scaled from the stated 35 mm flange: boss diameter about 0.68 of the flange | +-4 mm |
| `tube_od` | 17 mm | S1 render, scaled from the stated 35 mm flange: slotted tube about 0.48 of the flange | +-3 mm |
| `bore` | 13 mm | S1 render (blue bushing, 325 px view): bore about 0.37 of the flange | +-3 mm |
| `slot_w` | 2 mm | est. from the purple tube image: narrow axial slots between three tongues | +-1 mm |
| `slot_l` | 26 mm | S1 render, scaled: slots run about 0.4 of the axial length from the tube tips | +-5 mm |
| `n_slots` | 3 slots | S1 render: three tongues (purple tube image shows two slits and a wide tongue; yellow shows three tongues) | +-1 |

## What the evidence pins down

- 65 x 35 mm, LPBF, Ti64, spring base for Kawasaki diesel engines (S1)

## Still guessed

- slot count and widths
- bore and wall
- tongue tip hooks (the render shows a chamfered tip, simplified)
- **Plausible, not from evidence:** 65 mm as the axial length and 35 mm as the flange diameter
- **Plausible, not from evidence:** three slots; the inner bore and wall thickness (inside is not visible)

## Model and FT-1

- Bounding box 35.0 × 35.0 × 65.0 mm, volume 16.0 cm³ (70.9 g in Ti-6Al-4V by handbook density; 42.7 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.429x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.314 (up axis y, height 34.99 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.429 (up axis y, height 34.99 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.308 (up axis x, height 35.0 mm)
- Fine features: none flagged
- Full-size section that fits: the whole part at 0.43x fits D40 lying down; a full-size 11 mm slice through the flange (35 mm wide) fits T3

## Printing it on FT-1

At full size 35 mm wide and 65 mm long, it fits neither D40 (39.8 x 15) nor T3's 11 mm height. Print at 0.43x on D40 (15 x 28 mm, lying down), or an 11 mm slice through the flange at full size on T3.

## Notes

65 mm is read as the axial length and 35 mm as the flange diameter (the earlier D-grade guess had them as diameter and height).
