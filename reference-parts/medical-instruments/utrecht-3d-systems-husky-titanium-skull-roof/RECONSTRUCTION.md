# Patient-specific titanium skull roof with porous edge (Utrecht / 3D Systems, husky; representative size): reconstruction

Closes a craniectomy defect over the brain of a dog after tumor removal; the porous edge lets the skull bone grow into the implant (S2).

Catalog row `utrecht-3d-systems-husky-titanium-skull-roof` in [`../catalog.md`](../catalog.md). Process metal 3D printing (process not named), material titanium (grade not stated; drawn as Ti-6Al-4V). **Fidelity D**: stated: titanium, porous edge for bone ingrowth, patient-specific skull roof for a husky (S1, S2). No dimension was found; size, curvature, pores and screw holes are estimated.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`utrecht-3d-systems-husky-titanium-skull-roof.step`](utrecht-3d-systems-husky-titanium-skull-roof.step), [`utrecht-3d-systems-husky-titanium-skull-roof.stl`](utrecht-3d-systems-husky-titanium-skull-roof.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Additive manufacturing of titanium implants for skull reconstruction in 2 dogs after bone tumour excision](https://doi.org/10.1055/s-0042-1758679) (VCOT Open 6(1):e61-e66 (van den Brink E, Grinwis G, Willemsen K, Driessen F, Boroffka S, Meij B), 2023) | CC BY 4.0 | abstract/search snippets; quotes: 670 days |
| S2 | [Dog fitted with new 3D-printed skull roof](https://www.uu.nl/en/news/dog-fitted-with-new-3d-printed-skull-roof) (Utrecht University news, 2019-02-04) | copyrighted | text, photo; quotes: a porous titanium edge can be printed / 3D systems from Leuven, Belgium |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. A 1.2 mm spherical shell (R = 58 mm) is cut to a 70 x 56 mm ellipse (estimated; no size found).
2. A 7 mm band along the edge is perforated with 1.6 mm pores at 3 mm staggered pitch to stand in for the porous edge.
3. Ten 2.0 mm screw holes sit just inside the band.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `len` | 70 mm | est.: craniectomy plus rim over a large-dog calvarium | +-25 % |
| `wid` | 56 mm | est.: same | +-25 % |
| `R` | 58 mm | est.: calvarium radius of a husky-size dog (spherical stand-in) | +-25 % |
| `t` | 1.2 mm | est.: shell thickness of a cranial plate | +-0.5 mm |
| `band` | 7 mm | est.: width of the porous edge band (S2 states a porous edge, not its width) | +-3 mm |
| `pore_d` | 1.6 mm | est.: representative pore (the real lattice cell size is not published) | +-0.6 mm |
| `pore_pitch` | 3 mm | est.: representative pore pitch | +-1 mm |
| `n_screw` | 10 count | est.: screw holes inside the porous band's inner edge | +-4 |
| `screw_d` | 2 mm | est.: 1.5-2.0 mm CMF screw clearance | +-0.4 mm |

## What the evidence pins down

- a porous edge on a patient-specific titanium skull roof (S2)

## Still guessed

- size
- thickness
- pore size and pattern
- screw count and position
- **Plausible, not from evidence:** spherical cap standing in for the husky skull
- **Plausible, not from evidence:** elliptic outline
- **Plausible, not from evidence:** a perforated band of 1.6 mm round pores as the porous edge (the real edge is a printed lattice)
- **Plausible, not from evidence:** ten screw holes just inside the porous band

## Model and FT-1

- Bounding box 70.0 × 56.0 × 13.3 mm, volume 3.7 cm³ (None g in titanium (grade not stated; drawn as Ti-6Al-4V) by handbook density; 9.8 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.829x on T3 (112 x 51 mm, 11 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.829 (up axis z, height 13.26 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.511 (up axis z, height 13.26 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.297 (up axis z, height 13.26 mm)
- Fine features: none flagged
- Full-size section that fits: the whole shell at reduced scale, or a 40 mm piece of the porous edge at full size

## Printing it on FT-1

About 70 x 56 x 13 mm at full size; does not fit FT-1 whole. Print at about 0.8x on the T3 plate, or print a section of the edge at full
size. The 1.2 mm shell and 1.6 mm pores are above the 0.40 and 0.8 mm lines.
