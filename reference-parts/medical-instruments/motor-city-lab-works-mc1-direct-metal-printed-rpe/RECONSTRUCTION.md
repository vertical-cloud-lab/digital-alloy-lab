# MC1 Direct Metal Printed RPE (Motor City Lab Works): laser-sintered CoCr bonded palatal expander with partial-coverage islands (Coleman 2021): reconstruction

A bonded rapid palatal expander for transverse maxillary deficiency: instead of banded molars it has printed partial-coverage metal islands cemented to the lingual surfaces, with openings over the first molars so a debanding plier can lift it off. The metal on the cusps opens the bite slightly.

Catalog row `motor-city-lab-works-mc1-direct-metal-printed-rpe` in [`../catalog.md`](../catalog.md). Process LPBF (laser sintering), material CoCr. **Fidelity D**: S1 is a clinical technique note: it states the concept (laser-sintered CoCr, partial-coverage metal islands on molars and premolars, occlusal openings at the first molars, optional extensions to lingual cusps) but no dimension. Metal thickness (0.7 mm, from another printed expander), island heights, the arch, the screw and the connectors are all estimates.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`motor-city-lab-works-mc1-direct-metal-printed-rpe.step`](motor-city-lab-works-mc1-direct-metal-printed-rpe.step), [`motor-city-lab-works-mc1-direct-metal-printed-rpe.stl`](motor-city-lab-works-mc1-direct-metal-printed-rpe.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Cementation and removal of 3D-printed expanders (J Clin Orthod 55(9):571-573)](https://www.jco-online.com/media/39940/2021_09_571_coleman.pdf) (Coleman G, 2021) | copyrighted, cited only | text and figs. 1-2 (read, not reproduced): laser-sintered chromium-cobalt expander designed on an intraoral scan with partial-coverage metal 'islands' on the maxillary molars and premolars, occlusal openings at the first molars, optional extensions to the lingual cusps of the premolars and second molars, bonded with cement on the lingual surfaces; the cusp metal opens the bite slightly. No dimensions are stated |
| S2 | [CAD-CAM design and 3-dimensional printing of mini-implant retained orthodontic appliances (Am J Orthod Dentofacial Orthop 154(6):877-882)](https://doi.org/10.1016/j.ajodo.2018.07.013) (Graf S, Vasudavan S, Wilmes B, 2018) | copyrighted, cited only | analog: first laser-melted CoCr expander frame; 0.7 mm metal, 0.05 mm bonding space, 1.2 mm wires; the article cites it as the first direct-printed expander |
| S3 | [Wheeler's Dental Anatomy, Physiology and Occlusion, 10th ed. (tooth-measurement tables)](https://doi.org/10.1016/C2012-0-01325-2) (Nelson SJ, 2015) | copyrighted, cited only | mean maxillary crown sizes (MAX_TEETH in _lib/dental.py) |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. S1 gives the concept and no dimensions, so the metal thickness (0.7 mm) is taken from the first printed expander
   (S2), the crowns from mean tooth sizes (S3) on a 60 x 42 mm arch.
2. Each island is a palatal half-shell 4.5 mm tall with a 0.05 mm bonding space and, over the premolars and second
   molars, an occlusal half-cap; the first molar has none (the occlusal opening).
3. A 1.2 mm wire joins the four islands of each side along the palatal face and runs to a screw block.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `metal_t` | 0.7 mm | est.: printed CoCr shell thickness of the analog appliance in S2 (not stated in S1) | +-0.3 mm |
| `bond_gap` | 0.05 mm | est.: usual cement space, as in S2 | +-0.02 mm |
| `island_h` | 4.5 mm | est.: palatal island covers the lingual crown from the cusp tips down about 4.5 mm (partial coverage; S1 figs. 1-2) | +-1.5 mm |
| `tooth_clear` | 0.3 mm | est.: islands narrowed so neighboring islands do not touch (printed as separate islands, joined by the wire) | +-0.2 mm |
| `wire_dia` | 1.2 mm | est.: connecting wire of S2's frame (1.2 mm); S1 shows similar thin connectors | +-0.3 mm |
| `arch_w` | 60 mm | est.: mean adult maxillary arch width (S3) | +-4 mm |
| `arch_d` | 42 mm | est.: mean adult maxillary arch depth (S3) | +-4 mm |
| `arch_p` | 2.6 - | est.: arch-form exponent | +-0.3 |
| `screw_w` | 11 mm | est.: closed body of a 10 mm hyrax-type screw (bought, drawn as a block) | +-25 % |
| `screw_l` | 8 mm | est.: screw body front to back | +-25 % |
| `screw_t` | 3.6 mm | est.: screw body thickness | +-25 % |
| `screw_zc` | 12 mm | est.: screw center about 2 mm below the palatal vault at the first molars | +-2 mm |
| `screw_range` | 10 mm | est.: typical hyrax screw expansion range (not stated) | +-30 % |

## What the evidence pins down

- the layout: four islands a side (premolars, first molar with opening, second molar) on a laser-sintered CoCr frame, bonded to the lingual surfaces, no bands (S1)

## Still guessed

- every dimension
- the screw's type and size
- how the islands are linked to the screw (S1 describes the frame as resembling a cast Hyrax-type expander)
- **Plausible, not from evidence:** islands as palatal half-bands with an occlusal half-cap on both premolars and the second molars (the second-molar caps are S1's 'optional extensions')
- **Plausible, not from evidence:** the first-molar island without a cap (S1: occlusal openings at the first molars)
- **Plausible, not from evidence:** 1.2 mm wires joining the islands along the palate and to the screw
- **Plausible, not from evidence:** the expansion screw as a plain 11 x 8 x 3.6 mm block

## Model and FT-1

- Bounding box 59.6 × 30.1 × 14.6 mm, volume 0.9 cm³ (7.7 g in CoCr by handbook density; 2.5 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.756x on T3 (112 x 51 mm, 11 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.756 (up axis z, height 14.55 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.591 (up axis z, height 14.55 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.348 (up axis y, height 30.06 mm)
- Fine features: none flagged
- Full-size section that fits: one premolar island with its cap and the first-molar island at full size on the D40 plate

## Printing it on FT-1

The frame is about 60 x 30 x 15 mm, so it fits neither the D40 plate (36 mm) nor T3's 11 mm height at full size; print
it at 0.75 scale lying flat on T3, or one side's four islands at full size on the D40 plate. The 0.7 mm shells are
above FT-1's 0.40 mm line; the cap edges and the long 1.2 mm wires need supports. CoCr is the real alloy; 316L or
17-4PH are FT-1 stand-ins.
