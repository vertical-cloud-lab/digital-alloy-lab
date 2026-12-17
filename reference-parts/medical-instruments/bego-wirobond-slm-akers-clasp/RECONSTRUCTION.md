# SLM CoCr Akers clasp with occlusal rest and holding bar, lower first molar (BEGO Wirobond C+, Concept Laser M2 cusing; in-vitro retention and fit study): reconstruction

The retainer of a removable partial denture on a lower first molar: the occlusal rest carries the denture's vertical load into the tooth, the flexible buccal arm springs over the height of contour into a 0.5 mm undercut to hold the denture in, and the lingual arm braces against it. S1 printed it by SLM with a holding bar for its pull-off tests and found its retention held up better over 7,200 cycles than a cast clasp's.

Catalog row `bego-wirobond-slm-akers-clasp` in [`../catalog.md`](../catalog.md). Process SLM (LPBF), material CoCr. **Fidelity B**: the clasp's own numbers are stated in S1's Methods: the half-round tip 0.8 mm thick and 1.6 mm wide, the 15 mm arm (tooth 46), the 0.5 mm undercut engaged by the tip third, the occlusal rest seat (1.5 mm deep, 1/3 of the buccolingual and 1/4 of the mesiodistal width) and the 3 x 25 mm holding bar parallel to the insertion path. The abutment is S1's standard 3Shape molar, not dimensioned: it is drawn as a mean lower first molar (S2) whose surface is the clasp's inner surface. Estimated: the 2.4 mm shoulder (the taper), the arm's height profile, the proximal plate, the lingual arm's course and the tooth's contour between the tabulated widths.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`bego-wirobond-slm-akers-clasp.step`](bego-wirobond-slm-akers-clasp.step), [`bego-wirobond-slm-akers-clasp.stl`](bego-wirobond-slm-akers-clasp.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Retentive force and fitness accuracy of cobalt-chrome alloy clasps for removable partial denture fabricated with SLM technique (J Prosthodont Res 66(3):459-465)](https://doi.org/10.2186/jpr.JPR_D_21_00017) (Zhang M, Gan N, Qian H, Jiao T, 2022) | copyrighted, cited only (free to read on J-STAGE) | Methods 2.1-2.2: standard lower first premolar and first molar from the 3Shape library with a type I survey line and 0.25 or 0.5 mm undercut; occlusal rest seat 1.5 mm deep, 1/3 of the molar's buccolingual and 1/4 of its mesiodistal dimension; guide planes on the proximal and lingual surfaces; teeth on a 10 mm cube; Akers clasp with the buccal third of the retentive arm in the undercut; clasp tip 0.8 mm thick and 1.6 mm wide, semicircular section; arm 15 mm on tooth 46 (11 mm on 44); holding bar 3 mm x 25 mm parallel to the insertion path on the occlusal rest; Wirobond C+, M2 cusing Multilaser, 160 W, 800 mm/s, 30 um layers, built perpendicular to the holding bar. Fig. 2a STL of the SLM clasp |
| S2 | [Wheeler's Dental Anatomy, Physiology and Occlusion, 10th ed., tooth-measurement tables (mean crown sizes of the permanent mandibular teeth)](https://shop.elsevier.com/books/wheelers-dental-anatomy-physiology-and-occlusion/nelson/978-0-323-26323-2) (Nelson SJ (Elsevier), 2015) | copyrighted, cited only | mean mandibular first molar crown: 11.0 mm mesiodistal (9.0 at the cervix), 10.5 mm buccolingual (9.0 at the cervix), 7.5 mm tall (also in _lib/dental.py MAND_TEETH) |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. S1's abutment is a standard 3Shape lower first molar with a 0.5 mm undercut, a 1.5 mm deep rest seat 1/3 of the
   buccolingual and 1/4 of the mesiodistal width, and guide planes. Here it is a mean lower first molar (S2: 11.0 x
   10.5 mm, 9.0 x 9.0 mm at the cervix): a ruled loft of ellipses with its height of contour at 2.4 mm, a flat
   mesial guide plane (0.4 mm deep) and a 3.5 x 2.75 x 1.5 mm rest seat at the mesial marginal ridge.
2. The arms are round rods (cones between points with spheres at the joints) whose centerline lies on the tooth
   surface, tapering from 2.4 mm at the shoulder to S1's 1.6 mm at the tip; subtracting the tooth leaves a
   half-round arm that hugs the tooth and is 0.8 mm thick and 1.6 mm wide at the tip, as S1 states.
3. The buccal arm runs 15 mm (S1) from the mesiobuccal line angle around the buccal surface, descending from 4.2 mm
   to the height where the tooth lies 0.5 mm inside its height of contour (the undercut). The lingual arm runs
   15 mm at 3.2 mm, above the survey line.
4. A 1.0 x 4 mm proximal plate on the guide plane joins the rest and both arms, and S1's 3 mm x 25 mm holding bar
   stands on the rest, parallel to the insertion path.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `tooth_md` | 11 mm | S2 table (mean): mandibular first molar crown, mesiodistal | +-0.5 mm |
| `tooth_bl` | 10.5 mm | S2 table (mean): mandibular first molar crown, buccolingual | +-0.5 mm |
| `tooth_md_cervix` | 9 mm | S2 table (mean): mesiodistal at the cervix | +-0.5 mm |
| `tooth_bl_cervix` | 9 mm | S2 table (mean): buccolingual at the cervix | +-0.5 mm |
| `tooth_h` | 7 mm | S2 table (mean) 7.5 mm crown, less 0.5 mm: the occlusal surface is drawn flat at mid-cusp height (est.) | +-0.5 mm |
| `hoc_z` | 2.4 mm | est.: height of contour in the cervical third, as on a lower molar's buccal surface | +-0.7 mm |
| `guide_plane_cut` | 0.4 mm | est.: the mesial guide plane takes 0.4 mm off the proximal contour (S1 states guide planes but not their size) | +-0.2 mm |
| `tip_w` | 1.6 mm | S1 2.2 (stated): clasp tip 1.6 mm wide, semicircular section | +-0.05 mm |
| `tip_t` | 0.8 mm | S1 2.2 (stated): clasp tip 0.8 mm thick (= half the width: a half-round) | +-0.05 mm |
| `shoulder_w` | 2.4 mm | est.: the arm tapers to the tip from 1.5 times its width at the shoulder, a usual cast clasp proportion (S1 gives only the tip) | +-0.4 mm |
| `arm_len` | 15 mm | S1 2.2 (stated): clasp arm 15 mm on tooth 46 (11 mm on tooth 44) | +-0.5 mm |
| `undercut` | 0.5 mm | S1 2.1-2.2 (stated): the tip third engages a 0.5 mm undercut (0.25 mm in the other group) | exact |
| `arm_start_deg` | 200 deg | est.: the buccal arm leaves the clasp body at the mesiobuccal line angle | +-10 deg |
| `shoulder_z` | 4.2 mm | est.: the shoulder sits above the survey line, at the junction of the occlusal and middle thirds | +-0.7 mm |
| `lingual_z` | 3.2 mm | est.: the reciprocal (lingual) arm runs just above the survey line on the lingual guide plane; drawn with the same length and taper as the buccal arm | +-0.7 mm |
| `rest_depth` | 1.5 mm | S1 2.1 (stated): occlusal rest seat 1.5 mm deep | +-0.1 mm |
| `rest_bl_frac` | 0.333333 ratio | S1 2.1 (stated): rest seat 1/3 of the molar's buccolingual width | exact |
| `rest_md_frac` | 0.25 ratio | S1 2.1 (stated): rest seat 1/4 of the molar's mesiodistal length | exact |
| `plate_t` | 1 mm | est.: proximal (guide) plate 1.0 mm thick | +-0.3 mm |
| `plate_w` | 4 mm | est.: proximal plate 4 mm wide buccolingually | +-1 mm |
| `plate_bottom_z` | 1.5 mm | est.: the proximal plate ends 1.5 mm above the cervical line | +-0.5 mm |
| `bar_dia` | 3 mm | S1 2.2 (stated): holding bar 3 mm in diameter | exact |
| `bar_len` | 25 mm | S1 2.2 (stated): holding bar 25 mm long, parallel to the insertion path | exact |

## What the evidence pins down

- the arm: 15 mm long, half-round, ending 0.8 mm thick and 1.6 mm wide in a 0.5 mm undercut (S1)
- the rest seat: 1.5 mm deep, 3.5 x 2.75 mm on an 11 x 10.5 mm molar (S1 ratios on the S2 tooth)
- the 3 mm x 25 mm holding bar standing on the rest, parallel to the insertion path (S1)
- the build: M2 cusing Multilaser, 30 um layers, built perpendicular to the holding bar (S1)

## Still guessed

- the 3Shape library tooth's real contour and size
- the shoulder dimensions (taper)
- whether S1's lingual arm matches the buccal one (S1 describes only the retentive arm)
- the guide plate's size
- **Plausible, not from evidence:** the tooth contour (ruled loft of ellipses through the S2 widths, flat occlusal surface)
- **Plausible, not from evidence:** the buccal arm's course: from the mesiobuccal line angle at 4.2 mm, down a cosine to the 0.5 mm undercut
- **Plausible, not from evidence:** the lingual reciprocal arm at constant height with the buccal arm's length and taper
- **Plausible, not from evidence:** the proximal plate (1.0 x 4 mm) on a flat mesial guide plane
- **Plausible, not from evidence:** the rest drawn as a rounded block filling its seat

## Model and FT-1

- Bounding box 12.6 × 12.4 × 32.1 mm, volume 0.3 cm³ (2.2 g in CoCr by handbook density; 0.7 g in AlSi10Mg), valid solid: True.
- **FT-1:** fits full size on D40 (39.8 mm, 15 mm tall).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.889 (up axis y, height 12.38 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 1.11 (up axis x, height 12.6 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.645 (up axis x, height 12.6 mm)
- Fine features: none flagged
- Full-size section that fits: the clasp with a shortened holding bar (about 13 x 12 x 10 mm) at full size on the D25 sleeve, or the whole specimen lying on the D40 plate

## Printing it on FT-1

The whole specimen is about 13 x 12 mm across the clasp and 32 mm tall with its 25 mm holding bar. Lying with the
bar horizontal it fits the D40 plate's 35.8 mm circle within the 15 mm height; with the bar cut to 5 mm the clasp
fits upright on any FT-1 bed. S1 built it perpendicular to the holding bar, that is with the bar lying down and the
arms standing up, which keeps the arms' curved, thin inner faces off the supports. The 0.8 mm tip thickness is above
FT-1's 0.40 mm line, so the taper and the half-round section are a fair test of a real clasp. CoCr is the real
alloy; 316L or 17-4PH are FT-1's stand-ins.
