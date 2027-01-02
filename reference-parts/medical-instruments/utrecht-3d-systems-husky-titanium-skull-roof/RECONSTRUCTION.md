# Patient-specific titanium skull roof with porous edge (Utrecht / 3D Systems, husky; representative size): reconstruction

Closes a craniectomy defect over the brain of a dog after tumor removal; the porous edge lets the skull bone grow into the implant (S2).

Catalog row `utrecht-3d-systems-husky-titanium-skull-roof` in [`../catalog.md`](../catalog.md). Process LPBF (direct metal printing, 3D Systems ProX DMP 320), material Ti-6Al-4V ELI (grade 23). **Fidelity D**: S1, read in full, states the features (a press-fit body with five extensions over intact bone carrying the holes for six 2.0 mm screws, a porous mesh border of 70 % porosity, 500-600 um pores and Diamond cells, a midline ridge with suture holes) and the build (Ti-6Al-4V ELI on a ProX DMP 320), but no dimension of the implant, and its CT slices and photos have no scale. Size, curvature, thickness, the extensions' positions and the ridge are estimated.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`utrecht-3d-systems-husky-titanium-skull-roof.step`](utrecht-3d-systems-husky-titanium-skull-roof.step), [`utrecht-3d-systems-husky-titanium-skull-roof.stl`](utrecht-3d-systems-husky-titanium-skull-roof.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Additive manufacturing of titanium implants for skull reconstruction in 2 dogs after bone tumour excision](https://doi.org/10.1055/s-0042-1758679) (VCOT Open 6(1):e61-e66 (van den Brink E, Grinwis G, Willemsen K, Driessen F, Boroffka S, Meij B), 2023) | CC BY 4.0 | full text read in Utrecht University's repository copy: press-fit cranioplasty implant with five extensions over intact bone carrying screw holes, fixed with six 2.0 mm self-tapping titanium screws 6-8 mm long; a porous mesh border (70 % porous, 500-600 um pores, Diamond unit cell); a midline ridge with holes for suturing the temporal muscle fascia (four used); Ti-6Al-4V ELI grade 23 on a 3D Systems ProX DMP 320; polished, cleaned and sterilized (the second dog's implant: polished body, unpolished mesh edge); the osteoma measured about 4.2 x 4.4 x 5.1 cm, and resecting its recurrences with 10 mm margins took more than half of the calvarium. Figures (CT, surgical photos) have no scale |
| S2 | [Dog fitted with new 3D-printed skull roof](https://www.uu.nl/en/news/dog-fitted-with-new-3d-printed-skull-roof) (Utrecht University news, 2019-02-04) | copyrighted | text, photo; quotes: a porous titanium edge can be printed / 3D systems from Leuven, Belgium |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. A 1.2 mm spherical shell (R = 58 mm) is cut to a 70 x 56 mm ellipse (estimated; S1 gives the tumor, about 4.2 x
   4.4 x 5.1 cm, and says resection with 10 mm margins took more than half of the calvarium, but no implant size).
2. A 7 mm band along the edge is perforated with 1.6 mm pores at 3 mm staggered pitch to stand in for the porous
   border.
3. Five extensions reach 7 mm past the outline, following the same sphere; four carry one 2.2 mm screw hole and one
   carries two, for S1's six 2.0 mm screws.
4. A 4 mm wide, 2 mm high ridge runs along the midline, ending inside the porous border, with four 1.4 mm suture holes
   across it.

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
| `n_ext` | 5 count | S1 (stated): five extensions over intact bone, with screw holes | exact |
| `n_screw` | 6 count | S1 (stated): six 2.0 mm screws; drawn as one hole in four extensions and two in the fifth | exact |
| `screw_d` | 2.2 mm | est.: clearance for S1's 2.0 mm screws | +-0.2 mm |
| `ext` | 7 mm | est.: how far each extension reaches past the outline | +-3 mm |
| `ext_w` | 8 mm | est.: extension width | +-2 mm |
| `ridge_w` | 4 mm | est.: midline ridge width (S1 states the ridge, not its size) | +-1.5 mm |
| `ridge_h` | 2 mm | est.: ridge height above the shell | +-1 mm |
| `suture_d` | 1.4 mm | est.: suture hole diameter (S1: four holes used for the fascia) | +-0.4 mm |

## What the evidence pins down

- five screw extensions, six 2.0 mm screws, a porous border (70 %, 500-600 um, Diamond cell), a midline ridge with suture holes, Ti-6Al-4V ELI on a ProX DMP 320 (S1)

## Still guessed

- size, curvature and thickness
- the real lattice
- extension and screw positions
- the ridge's size and its holes
- **Plausible, not from evidence:** spherical cap standing in for the husky skull
- **Plausible, not from evidence:** elliptic outline, 70 x 56 mm
- **Plausible, not from evidence:** a perforated band of 1.6 mm round pores as the porous border (the real border is a Diamond-cell lattice with 0.5-0.6 mm pores)
- **Plausible, not from evidence:** five extensions at estimated positions, one hole in four of them and two in the fifth
- **Plausible, not from evidence:** a 4 x 2 mm midline ridge with four 1.4 mm suture holes across it

## Model and FT-1

- Bounding box 79.1 × 66.3 × 21.0 mm, volume 4.5 cm³ (None g in Ti-6Al-4V ELI (grade 23) by handbook density; 12.0 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.525x on T3 (112 x 51 mm, 11 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.525 (up axis z, height 20.96 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.441 (up axis z, height 20.96 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.256 (up axis z, height 20.96 mm)
- Fine features: smallest channel/hole 0.735 mm at 0.525 scale: near FT-1's resolution (< 0.8 mm, est.)
- Full-size section that fits: the whole shell at reduced scale, or a 40 mm piece of the porous edge with an extension at full size

## Printing it on FT-1

About 79 x 66 x 21 mm with the extensions; does not fit FT-1 whole. Print at reduced scale on the T3 plate, or print a
piece of the edge with an extension at full size. The 1.2 mm shell, 1.6 mm pores and 1.4 mm suture holes are above
the 0.40 and 0.8 mm lines; the real 0.5-0.6 mm lattice pores are below the hole line.
