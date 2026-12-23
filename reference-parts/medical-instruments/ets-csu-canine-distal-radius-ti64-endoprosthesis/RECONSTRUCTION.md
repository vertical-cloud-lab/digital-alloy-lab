# Patient-specific distal radial limb-sparing endoprosthesis (ETS / Universite de Montreal / CSU, LPBF Ti-6Al-4V; mean-dog drawing): reconstruction

After a dog's distal radius is removed for osteosarcoma, this one-piece implant fills the gap with a replica of the healthy radius, bolts proximally to the remaining radius and distally to metacarpals III and IV, fusing the wrist (pancarpal arthrodesis). It is printed to each dog's CT and used with a printed cutting guide (S1, S3).

Catalog row `ets-csu-canine-distal-radius-ti64-endoprosthesis` in [`../catalog.md`](../catalog.md). Process LPBF (EOS M280), material Ti-6Al-4V. **Fidelity D**: stated: Ti-6Al-4V on an EOSINT M280, 6 proximal 3.5 mm and 12 distal 2.7 mm screws, 6 holes proximally and two arms of 6 holes (S1, S2), stem 70 % of the canal, a 16 mm wide commercial comparator plate. The custom implant's overall length, thickness, spacer and stem sizes are not stated and are estimated, and the real implant is contoured to each dog's CT.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`ets-csu-canine-distal-radius-ti64-endoprosthesis.step`](ets-csu-canine-distal-radius-ti64-endoprosthesis.step), [`ets-csu-canine-distal-radius-ti64-endoprosthesis.stl`](ets-csu-canine-distal-radius-ti64-endoprosthesis.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Endoprotheses canines metalliques et guides de coupe plastiques personnalises: conception, fabrication et validation (doctoral thesis)](https://espace.etsmtl.ca/id/eprint/2182/1/TIMERCAN_Anatolie.pdf) (Timercan A, Ecole de technologie superieure, 2020) | CC BY-NC-ND (thesis notice), cited only | 6 x 3.5 mm cortical proximal screws in conical self-locking holes, 12 x 2.7 mm distal screws into metacarpals III and IV; stem diameter 70 % of the canal; 5 cm resection margin; commercial comparator 290 x 16 mm plate and 122 mm endoprosthesis; EOSINT M280, Ti-6Al-4V; density 4.41 g/cm3 |
| S2 | [Limb sparing in mammals using patient-specific endoprostheses and cutting guides (US 10,792,154 B2)](https://patents.google.com/patent/US10792154B2/en) (Socovar LP, Universite de Montreal, Colorado State University Research Foundation, 2020) | US patent (public domain drawings) | plate with a proximal portion of 6 mounting apertures and two distal arms of 6 apertures each |
| S3 | [Personalized 3D-printed endoprostheses for limb sparing in dogs: modeling and in vitro testing](https://doi.org/10.1016/j.medengphy.2019.07.005) (Timercan A, Brailovski V, Petit Y, Lussier B, Seguin B, Med Eng Phys, 2019) | copyrighted, cited only | design and test of the personalized implant |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. S1 and S2 fix the layout: a plate with 6 proximal apertures and two distal arms with 6 apertures each; 3.5 mm
   screws proximally and 2.7 mm distally; a stem sized to 70 % of the canal.
2. S1's commercial comparator (290 x 16 mm plate) sets the plate width (16 mm); the plate thickness (3.5 mm), the
   90 mm spacer, 6 mm stem and 50 mm stem length are estimated.
3. The spacer is an elliptic bar (22 x 16 mm section) under the plate; the plate ends in two 7.5 mm arms 4 mm apart.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `plate_w` | 16 mm | S1 sec. 3.1 comparator plate width (stated for the commercial plate); custom width not stated | +-30 % |
| `plate_t` | 3.5 mm | est.: thickness for 3.5 mm conical self-locking screw heads in Ti-6Al-4V | +-1 mm |
| `prox_holes` | 6 count | S1/S2 (stated): 6 proximal holes | exact |
| `prox_pitch` | 11 mm | est.: pitch for 3.5 mm screws (about 3 screw diameters, staggered in the real part) | +-2 mm |
| `arm_holes` | 6 count | S2 (stated): 6 apertures in each distal arm | exact |
| `arm_pitch` | 7 mm | est.: pitch for 2.7 mm screws | +-1.5 mm |
| `arm_w` | 7.5 mm | est.: arm width for a 2.7 mm screw on a metacarpal | +-1.5 mm |
| `arm_gap` | 4 mm | est.: gap between the two arms (metacarpals III and IV side by side) | +-2 mm |
| `spacer_len` | 90 mm | est.: replaces a distal radial resection; S1's comparator spacer is 122 mm, a shorter case is drawn | +-40 % |
| `spacer_a` | 11 mm | est.: half-width (medio-lateral) of the mirrored distal radius | +-3 mm |
| `spacer_b` | 8 mm | est.: half-depth (cranio-caudal) of the mirrored distal radius | +-2 mm |
| `stem_d` | 6 mm | S1: 70 % of an assumed 8.5 mm canal (the 70 % rule is stated, the canal is not) | +-30 % |
| `stem_len` | 50 mm | est.: intramedullary stem length | +-20 mm |
| `screw_head_hole` | 3.6 mm | S1 (stated 3.5 mm screws); hole drawn 3.6 mm with a 90 degree countersink | +-0.2 mm |
| `arm_hole` | 2.8 mm | S1 (stated 2.7 mm screws); hole 2.8 mm | +-0.1 mm |

## What the evidence pins down

- 6 + (2 x 6) screw holes, 3.5 mm proximal and 2.7 mm distal screws, plate width 16 mm (comparator), stem as 70 % of the canal, one LPBF Ti-6Al-4V piece (S1, S2)

## Still guessed

- spacer length and section
- plate thickness and length
- stem length
- carpal curvature
- **Plausible, not from evidence:** a straight plate on an elliptic spacer; the real plate is contoured to the dog's radius and carpus
- **Plausible, not from evidence:** a plain elliptic spacer for the mirrored radius replica
- **Plausible, not from evidence:** hole stagger and pitch; conical self-locking threads drawn as a plain seat (no thread)

## Model and FT-1

- Bounding box 210.0 × 22.0 × 18.5 mm, volume 36.6 cm³ (162.3 g in Ti-6Al-4V by handbook density; 97.8 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.535x on T3 (112 x 51 mm, 11 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.535 (up axis z, height 18.5 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.171 (up axis y, height 22.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.099 (up axis y, height 22.0 mm)
- Fine features: none flagged
- Full-size section that fits: the proximal plate with its six holes and the stem, at full size on the T3 plate

## Printing it on FT-1

The whole implant is about 210 mm long and does not fit FT-1; print the proximal 100 mm (plate with six holes and
a 50 mm stem section) on the T3 plate, lying flat. Holes of 3.6 mm and 2.8 mm are above the 0.8 mm line.
