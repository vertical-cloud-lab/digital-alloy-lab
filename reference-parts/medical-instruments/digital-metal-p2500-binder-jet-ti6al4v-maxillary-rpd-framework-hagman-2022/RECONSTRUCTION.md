# Binder-jetted Ti-6Al-4V maxillary removable partial denture framework (Digital Metal P2500; proof-of-concept study): reconstruction

The metal skeleton of an upper partial denture: straps on the lingual of the front teeth and the palate, a reciprocal arm on the molars, and grids that carry the acrylic saddles. S1 made one in Ti by binder jetting and one in CoCr by SLM from the same design; the Ti one did not fit without adjustment (gaps at the dental strap and reciprocal arm, over 0.5 mm of movement).

Catalog row `digital-metal-p2500-binder-jet-ti6al4v-maxillary-rpd-framework-hagman-2022` in [`../catalog.md`](../catalog.md). Process binder jet, material Ti-6Al-4V. **Fidelity D**: S1 states no dimension. It does say which teeth the framework meets (dental strap on 11-13 and 21-24, reciprocal arm on 16-17, an anterior palatal strap, no rests or clasps) and its masses (Ti 7.43 g), which fixes the metal volume near 1.7 cm3. The strap widths, thicknesses, grids and the arch are estimated on a mean-size maxilla, and the model's mass (about 4.5 g) falls short of S1's 7.43 g, so it is a lean version of the real framework: D.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`digital-metal-p2500-binder-jet-ti6al4v-maxillary-rpd-framework-hagman-2022.step`](digital-metal-p2500-binder-jet-ti6al4v-maxillary-rpd-framework-hagman-2022.step), [`digital-metal-p2500-binder-jet-ti6al4v-maxillary-rpd-framework-hagman-2022.stl`](digital-metal-p2500-binder-jet-ti6al4v-maxillary-rpd-framework-hagman-2022.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Additive Manufacturing of a Removable Partial Prosthesis in Titanium Using Binder Jetting Technology: A Brief Research Report (Front Manuf Technol 2:863593)](https://doi.org/10.3389/fmtec.2022.863593) (Hagman C, Svanborg P, 2022-04-25) | CC BY 4.0 (cited only; no figure reproduced) | Methods and Table 2: framework designed in 3Shape on a scanned partially edentulous maxilla, without occlusal rests or active clasps; a dental strap on teeth 11-13 and 21-24, an anterior palatal strap, a reciprocal arm on 16-17, minor connectors; built in Ti by a Digital Metal P2500 (binder jetting) and in CoCr by SLM; masses 7.43 g (Ti) and 15.66 g (CoCr). No dimension is stated |
| S2 | [Wheeler's Dental Anatomy, Physiology and Occlusion, 10th ed. (mean tooth sizes, via _lib/dental.py)](https://www.elsevier.com/books/wheelers-dental-anatomy-physiology-and-occlusion/nelson/978-1-4557-2848-1) (Nelson SJ, 2015) | copyrighted, cited only | mean maxillary tooth widths used to place the teeth |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. S1 gives the design in words and photographs only: teeth 11-13 and 21-24 carry a dental strap, 16-17 a reciprocal arm,
   the palate an anterior strap, and there are no rests or clasps. The teeth 14-15 and 25-27 are missing, so they get
   retention grids.
2. The straps are one 1.8 mm band swept along the arch from the right canine to the left first premolar, rising from
   the lingual surface of the teeth into the palate. Its width (18 mm) is taken wide to approach S1's 7.43 g in Ti; the model reaches about
   4.5 g, which is stated as a shortfall rather than tuned away.
3. A 1.5 x 1.0 mm grid of struts covers each edentulous ridge, joined to the strap by a 2 mm minor connector.
4. A 3.5 mm tall, 1.0 mm thick plate on the lingual of the right molars (16-17) is the reciprocal arm, joined to the right grid.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `mass_ti` | 7.43 g | S1 (stated): Ti framework 7.43 g | +-0.01 g |
| `density_ti` | 4.43 g/cm3 | handbook Ti-6Al-4V density (sintered binder-jet parts are a few percent less dense) | +-0.2 |
| `arch_width` | 60 mm | est.: mean maxillary arch width (S2) | +-4 mm |
| `arch_depth` | 42 mm | est.: mean maxillary arch depth (S2) | +-4 mm |
| `arch_exp` | 2.6  | est.: arch curve exponent | +-0.4 |
| `strap_width` | 18 mm | est.: dental plus anterior palatal strap width from the teeth into the palate, taken wide to approach S1's 7.43 g Ti mass (the model still reaches only about 4.5 g) | +-4 mm |
| `strap_t` | 1.8 mm | est.: strap thickness (binder-jet Ti frameworks are drawn thicker than SLM ones, about 1.5-2 mm, to survive depowdering and sintering) | +-0.2 mm |
| `recip_h` | 3.5 mm | est.: reciprocal arm height on the lingual of 16-17 | +-1 mm |
| `recip_t` | 1 mm | est.: reciprocal arm thickness | +-0.2 mm |
| `mesh_w` | 7 mm | est.: retention grid width over the edentulous ridge | +-1 mm |
| `mesh_bar` | 1.5 mm | est.: grid strut width | +-0.3 mm |
| `mesh_t` | 1 mm | est.: grid strut thickness | +-0.2 mm |
| `mesh_pitch` | 3.5 mm | est.: grid rung spacing | +-0.5 mm |
| `minor_w` | 2 mm | est.: minor connector diameter | +-0.3 mm |

## What the evidence pins down

- the framework meets teeth 11-13, 21-24 and 16-17 with straps and a reciprocal arm, no rests or clasps (S1)
- a Ti volume near 1677 mm3 from the stated 7.43 g (this model has 1014 mm3, 4.49 g at 4.43 g/cm3, so it is about 40 % light; the real framework is bulkier)
- built by binder jetting on a Digital Metal P2500 (S1)

## Still guessed

- the strap outline and widths
- the saddle grids
- sintering shrinkage compensation and build orientation (not reported)
- **Plausible, not from evidence:** a single horseshoe strap (dental strap plus anterior palatal strap) from 13 to 24, 18 mm wide, 1.8 mm thick
- **Plausible, not from evidence:** the vault curve of the strap and the grid positions over the 14-15 and 25-27 ridges
- **Plausible, not from evidence:** the minor connectors and the reciprocal arm shape and height
- **Plausible, not from evidence:** the framework has no rests or clasps, as S1 says; the real strap outline is not scaled from Fig. 1

## Model and FT-1

- Bounding box 62.4 × 35.6 × 10.3 mm, volume 1.0 cm³ (4.5 g in Ti-6Al-4V by handbook density; 2.7 g in AlSi10Mg), valid solid: True.
- **FT-1:** fits full size on T3 (112 x 51 mm, 11 mm tall).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 1.07 (up axis z, height 10.3 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.566 (up axis z, height 10.3 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.334 (up axis y, height 35.63 mm)
- Fine features: none flagged
- Full-size section that fits: the whole framework is 62 x 36 x 10 mm, so it fits the T3 plate at full size

## Printing it on FT-1

The framework is a thin (1.8 mm) horseshoe 62 mm across and 10 mm tall; it fits the T3 plate (112 x 51 x 11 mm) at
full size if laid flat. The 1.8 mm straps and 1.0 mm grid struts are above FT-1's 0.40 mm line. S1's Ti part was
binder jetted, which FT-1 cannot do; print it by LPBF in Ti-6Al-4V (or 316L, 17-4PH as stand-ins).
