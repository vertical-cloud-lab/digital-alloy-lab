# SLM single crowns in CoCr (remanium star CL) and Ti-6Al-4V (rematitan CL) on a Concept Laser Mlab cusing R (Kosice, 2018; one of each drawn): reconstruction

A single crown cemented on a prepared tooth. S1 built 30 crowns in each of the two Dentaurum laser-melting alloys on one small dental LPBF machine and compared how accurately each alloy reproduces the design.

Catalog row `tuke-mlab-cusing-r-remanium-rematitan-slm-crowns` in [`../catalog.md`](../catalog.md). Process SLM (LPBF), material CoCr. **Fidelity D**: S1 states the machine, the two Dentaurum powders, the count (30 + 30), the design and scanning method and the accuracy result, but no crown dimensions, tooth or wall; its fig. 1 shows crowns on the plate without a scale. Both crowns are drawn as full-contour crowns on a mean lower first molar (S2) with a typical preparation, so D.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`tuke-mlab-cusing-r-remanium-rematitan-slm-crowns.step`](tuke-mlab-cusing-r-remanium-rematitan-slm-crowns.step), [`tuke-mlab-cusing-r-remanium-rematitan-slm-crowns.stl`](tuke-mlab-cusing-r-remanium-rematitan-slm-crowns.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [A comparison of the quality of dental crowns from CoCr alloy and Ti-6Al-4V alloy manufactured by SLM technology](https://ojs.cvut.cz/ojs/index.php/CTJ/article/view/4704) (Technical University of Kosice (see the paper), 2018) | CC BY 4.0 (cited only; no figure reproduced) | 30 crowns of CoCr (remanium star CL, Dentaurum, 10-30 um powder) and 30 of Ti-6Al-4V (rematitan CL, Dentaurum, 15-45 um powder) built on a Concept Laser Mlab cusing R with the maker's recommended settings; crowns positioned and supported in 3Shape CAMbridge; annealed after the build; scanned with a Medit Identica scanner; 95 % of the surface within +-50 um; fig. 1 shows the crowns on the plate. No crown dimensions or tooth position |
| S2 | [Wheeler's Dental Anatomy, Physiology and Occlusion, 10th ed., tooth-measurement tables (mean crown sizes)](https://shop.elsevier.com/books/wheelers-dental-anatomy-physiology-and-occlusion/nelson/978-0-323-26323-2) (Nelson SJ (Elsevier), 2015) | copyrighted, cited only | mean lower first molar crown 11.0 x 10.5 mm, 7.5 mm tall (also in _lib/dental.py) |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. S1 gives the machine, the powders, the method and the accuracy (95 % of the surface within +-50 um), with no crown
   dimensions or tooth.
2. Each crown is a full-contour crown on a mean lower first molar (S2: 11.0 x 10.5 mm, 7.5 mm tall) over an 80 %
   preparation 5 mm tall with 6 deg walls and a 30 um cement space (all estimated).
3. One CoCr and one Ti-6Al-4V crown are drawn side by side 14 mm apart. Each is 406 mm3, so about
   3.4 g in CoCr and 1.8 g in Ti-6Al-4V.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `md` | 11 mm | S2 table (mean): mandibular first molar crown, mesiodistal (the tooth is not stated in S1) | +-1.5 mm |
| `bl` | 10.5 mm | S2 table (mean): mandibular first molar crown, buccolingual | +-1.5 mm |
| `h` | 7.5 mm | S2 table (mean): mandibular first molar crown height | +-1.5 mm |
| `prep_frac` | 0.8 ratio | est.: prepared tooth is about 80 % of the crown width at its base | +-0.07 |
| `prep_h` | 5 mm | est.: usual 4-5 mm axial height of a crown preparation | +-1 mm |
| `taper` | 6 deg | est.: usual 6 deg per-wall taper | +-2 deg |
| `gap` | 0.03 mm | est.: cement space (S1 does not state one) | +-0.02 mm |
| `spacing` | 14 mm | est.: the CoCr and Ti crowns are drawn side by side 14 mm apart; S1 built 30 of each | n/a |

## What the evidence pins down

- Concept Laser Mlab cusing R, maker's recommended settings, annealed after the build (S1)
- remanium star CL (CoCr, 10-30 um) and rematitan CL (Ti-6Al-4V grade 5, 15-45 um) from Dentaurum (S1)
- 95 % of each crown's surface within +-50 um of the design (S1)

## Still guessed

- the crowns' tooth, size and wall
- their orientation and supports on the plate
- **Plausible, not from evidence:** which tooth: a lower first molar, drawn as the example
- **Plausible, not from evidence:** full-contour crowns (S1 says 'dental crowns'; copings are as likely)
- **Plausible, not from evidence:** the 80 % preparation, 6 deg taper and 30 um cement space
- **Plausible, not from evidence:** two crowns side by side (S1 built 30 of each alloy)

## Model and FT-1

- Bounding box 25.9 × 11.3 × 7.5 mm, volume 0.8 cm³ (6.7 g in CoCr by handbook density; 2.2 g in AlSi10Mg), valid solid: True.
- **FT-1:** fits full size on T3 (112 x 51 mm, 11 mm tall), D40 (39.8 mm, 15 mm tall).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 1.47 (up axis z, height 7.5 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 1.38 (up axis z, height 7.5 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.804 (up axis z, height 7.5 mm)
- Fine features: none flagged
- Full-size section that fits: both crowns at full size (about 25 x 11 x 7.5 mm)

## Printing it on FT-1

Each crown is about 11 x 10.5 x 7.5 mm, so both fit any FT-1 bed at full size, open side down with internal supports
as dental labs build them. A plate of them printed in one alloy and scanned against the design repeats S1's test
(95 % of the surface within +-50 um). CoCr and Ti-6Al-4V are the real alloys; 316L or 17-4PH are FT-1's stand-ins.
