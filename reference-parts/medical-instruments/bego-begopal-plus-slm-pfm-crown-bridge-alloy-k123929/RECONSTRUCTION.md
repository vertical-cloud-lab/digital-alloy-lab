# SLM CoCr crown and bridge framework (BegoPal+ powder, 510(k) K123929), typical upper posterior three-unit bridge: reconstruction

The metal framework of a porcelain-fused-to-metal crown or bridge: copings cemented on prepared teeth that carry fired porcelain. The 510(k) clears BegoPal+ powder (palladium-containing CoCr) for SLM of such frameworks.

Catalog row `bego-begopal-plus-slm-pfm-crown-bridge-alloy-k123929` in [`../catalog.md`](../catalog.md). Process SLM (LPBF), material CoCr. **Fidelity D**: K123929 (S1) names crown and bridge frameworks and SLM but contains no geometry at all. Every dimension here is a mean tooth size (S3) or a typical design value (0.5 mm copings, about 7 mm2 connectors, 80 % preparation): none is stated for this product. The model is a typical three-unit framework of this class, not the maker's design.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`bego-begopal-plus-slm-pfm-crown-bridge-alloy-k123929.step`](bego-begopal-plus-slm-pfm-crown-bridge-alloy-k123929.step), [`bego-begopal-plus-slm-pfm-crown-bridge-alloy-k123929.stl`](bego-begopal-plus-slm-pfm-crown-bridge-alloy-k123929.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [K123929 BEGOPAL+ (palladium-containing CoCr powder for SLM; crown and bridge frameworks)](https://fda.innolitics.com/device/K123929) (US FDA, via fda.innolitics.com, 2013-03-14) | US-gov public domain | indication (crown and bridge frameworks, 21 CFR 872.3710), SLM processing and compatible systems (EOSINT M 270/M 280, SLM 125HL/250HL); no geometry |
| S2 | [BEGO USA case study (German): DMLS dental restorations on EOSINT M 270](https://www.eos.info/01_parts-and-applications/case_studies_applications_parts/_case_studies_pdf/de_cases/cs_m_medical_begousa_de.pdf) (EOS GmbH, 2017-11) | copyrighted, cited only | a CoCr three-unit bridge framework made by LPBF as the product's typical form |
| S3 | [Wheeler's Dental Anatomy, Physiology and Occlusion, 10th ed., tooth-measurement tables (mean crown sizes)](https://shop.elsevier.com/books/wheelers-dental-anatomy-physiology-and-occlusion/nelson/978-0-323-26323-2) (Nelson SJ (Elsevier), 2015) | copyrighted, cited only | mean crown widths and heights of the abutment and pontic teeth (also in _lib/dental.py) |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. The sources give no dimensions, so the framework is a typical three-unit bridge: abutment teeth and a pontic of
   mean size (S3), in a row with contacts 0.4 mm apart.
2. Each abutment gets a 0.5 mm thick elliptical coping over a preparation of 80 % of the crown width, 5 mm tall with 6 deg taper walls.
3. The pontic substructure is the mean pontic reduced by 1 mm per side, with its lowest point 1 mm above the cervical plane.
4. Two elliptical connectors of about 7 mm2 join the copings to the pontic at 55 % of the preparation height.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `abut_a_md` | 7 mm | S3 table (mean): first premolar crown, mesiodistal | +-0.5 mm |
| `abut_a_bl` | 9 mm | S3 table (mean): first premolar crown, buccolingual | +-0.5 mm |
| `abut_a_h` | 8.5 mm | S3 table (mean): first premolar crown height | +-0.5 mm |
| `pontic_md` | 6.5 mm | S3 table (mean): second premolar crown, mesiodistal | +-0.5 mm |
| `pontic_bl` | 9 mm | S3 table (mean): second premolar crown, buccolingual | +-0.5 mm |
| `pontic_h` | 8.5 mm | S3 table (mean): second premolar crown height | +-0.5 mm |
| `abut_b_md` | 10 mm | S3 table (mean): first molar crown, mesiodistal | +-0.5 mm |
| `abut_b_bl` | 11 mm | S3 table (mean): first molar crown, buccolingual | +-0.5 mm |
| `abut_b_h` | 7.5 mm | S3 table (mean): first molar crown height | +-0.5 mm |
| `prep_frac` | 0.8 ratio | est.: prepared abutment is about 80 % of the crown width at the cervical margin after axial reduction (not stated) | +-0.07 |
| `prep_h` | 5 mm | est.: usual 4-5 mm axial height of a crown preparation | +-1 mm |
| `taper` | 6 deg | est.: usual 6 deg per-wall taper of a crown preparation | +-2 deg |
| `wall` | 0.5 mm | est.: usual minimum metal thickness of an LPBF CoCr coping, 0.5 mm (the first-attempt catalog note cites 0.5 mm copings for three-unit FDPs) | +-0.1 mm |
| `conn_area` | 7 mm2 | est.: usual minimum posterior connector cross-section, about 7 mm2 (catalog note) | +-1.5 mm2 |
| `conn_h` | 3.4 mm | est.: connector height (occluso-gingival), taller than wide as is usual | +-0.5 mm |
| `pontic_reduce` | 1 mm | est.: the pontic substructure is the pontic crown reduced by this on each side to leave room for ceramic | +-0.4 mm |
| `ridge_lap` | 1 mm | est.: lowest point of the pontic substructure above the cervical plane | +-0.5 mm |
| `embrasure` | 0.4 mm | est.: gap between neighboring crowns' outer surfaces at the contact | +-0.3 mm |
| `conn_w` | 2.62 mm | derived: area / (pi/4 x height) | +-0.4 mm |

## What the evidence pins down

- a three-unit CoCr framework of mean-size upper first premolar, second premolar (pontic) and first molar teeth, about 25 mm long and 11 mm wide (typical, S3); SLM processing of a CoCr powder (S1)

## Still guessed

- every dimension of the real product
- the arch curvature, occlusal anatomy, margin design
- the build orientation and supports
- **Plausible, not from evidence:** the whole framework shape: two copings (elliptical, lofted) joined by two elliptical connectors to a reduced pontic substructure, in a straight row (a real bridge follows the arch curve)
- **Plausible, not from evidence:** preparation size and taper, coping wall, connector size, pontic reduction

## Model and FT-1

- Bounding box 23.6 × 9.8 × 8.0 mm, volume 0.3 cm³ (2.6 g in CoCr by handbook density; 0.8 g in AlSi10Mg), valid solid: True.
- **FT-1:** fits full size on T3 (112 x 51 mm, 11 mm tall), D40 (39.8 mm, 15 mm tall).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 1.38 (up axis z, height 8.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 1.52 (up axis z, height 8.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.881 (up axis z, height 8.0 mm)
- Fine features: none flagged
- Full-size section that fits: the whole bridge framework at full size (about 25 mm long) on the T3 plate

## Printing it on FT-1

The framework is about 25 mm long, 11 mm wide and 8 mm tall, so it prints whole at full size on the T3 plate
(108 x 47 mm usable). It is open on the underside of the copings: print it occlusal side down with supports in the
copings, or on its side. The 0.5 mm walls are above FT-1's 0.40 mm line. CoCr is the real alloy; 316L or 17-4PH are
FT-1's stand-ins.
