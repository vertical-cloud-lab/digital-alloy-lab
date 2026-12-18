# SLM CoCr band-and-loop space maintainer on a maxillary first permanent molar (Song et al. 2026): reconstruction

A fixed space maintainer for children: the band is cemented on the first permanent molar and the loop holds the gap of a lost second primary molar so the permanent tooth can erupt into place. S1 tested the printed CoCr version against a soldered stainless-steel one for fracture and bond strength.

Catalog row `chosun-slm-cocr-band-and-loop-space-maintainer` in [`../catalog.md`](../catalog.md). Process SLM (LPBF), material CoCr. **Fidelity B**: the band thickness (0.5 mm), cement space (0.06 mm), loop length (7 mm) and loop thickness (1.0 mm) are stated in S1's Methods, as is the abutment (maxillary first permanent molar). Estimated: the molar's size (mean crown, S2), the band height, the loop width and its cross-section shape. Single-molar model on a standard crown, not the typodont scan.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`chosun-slm-cocr-band-and-loop-space-maintainer.step`](chosun-slm-cocr-band-and-loop-space-maintainer.step), [`chosun-slm-cocr-band-and-loop-space-maintainer.stl`](chosun-slm-cocr-band-and-loop-space-maintainer.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Comparison of Mechanical Performance Between Conventional Stainless Steel and 3D-Printed Cobalt-Chromium Band and Loop Space Maintainers (J Korean Acad Pediatr Dent 53(2):217-232)](https://doi.org/10.5933/jkapd.2026.53.2.217) (Song J, Jih M, Park S, Lee N, 2026) | CC BY-NC 4.0 (cited only; no figure reproduced) | Methods: designed on an intraoral scan of a pediatric typodont with a missing maxillary second primary molar, band on the first permanent molar, band thickness 0.5 mm, loop length 7 mm (fracture test) or 10 mm (bond test), cement space 0.06 mm, loop thickness 1.0 mm (F2) or 1.5 mm (F3); auxiliary wire-like structures on the buccal and lingual band surfaces; SLM Co-Cr (Co 61.5, Cr 28.1, Mo 5.3, W 5.0, Si 1.0 wt%) on a Shining 3D EP-M150. Band height and loop width not stated |
| S2 | [Wheeler's Dental Anatomy, Physiology and Occlusion, 10th ed. (tooth-measurement tables)](https://doi.org/10.1016/C2012-0-01325-2) (Nelson SJ, 2015) | copyrighted, cited only | mean maxillary first molar crown (10.0 x 11.0 mm) used for the band outline |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. S1 states the CAD settings: 0.5 mm band, 0.06 mm cement space, 7 mm loop, 1.0 mm loop thickness.
2. The band is an elliptical shell around a mean maxillary first molar (10 x 11 mm, S2), 4 mm tall (estimated).
3. The loop is two 1.0 mm round wires leaving the band's mesial buccal and lingual corners 7 mm apart, running
   7 mm mesially and closed by a cross wire.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `band_t` | 0.5 mm | S1 Methods (stated): band thickness 0.5 mm | +-0.02 mm |
| `bond_gap` | 0.06 mm | S1 Methods (stated): cement space 0.06 mm | exact |
| `loop_len` | 7 mm | S1 Methods (stated): loop length 7 mm (fracture-test design; 10 mm in the bond test) — taken as the length from the band's mesial surface to the loop's end | +-0.5 mm |
| `loop_d` | 1 mm | S1 Methods (stated): loop thickness 1.0 mm (F2; the F3 group is 1.5 mm), drawn as a round wire since the cross-section shape is not stated | +-0.05 mm |
| `loop_r` | 1 mm | est.: corner radius of the loop's centerline (not stated; drawn rounded so the loop is one smooth wire) | +-0.5 mm |
| `loop_w` | 7 mm | est.: loop spans most of the adjacent tooth's buccolingual width (not stated) | +-1.5 mm |
| `band_h` | 4 mm | est.: usual molar band height (not stated) | +-1.0 mm |
| `md` | 10 mm | S2 (mean maxillary first molar mesiodistal width) | +-1 mm |
| `bl` | 11 mm | S2 (mean maxillary first molar buccolingual width) | +-1 mm |

## What the evidence pins down

- a 0.5 mm CoCr band with 0.06 mm cement space and a 1.0 mm loop projecting 7 mm from the band (S1)
- the 1.5 mm and 10 mm loop variants are the other stated designs (not drawn)

## Still guessed

- band height and the buccal/lingual outline
- loop width and shape
- how the wires blend into the band (S1 mentions auxiliary wire-like structures on the band surfaces)
- **Plausible, not from evidence:** the loop as a rectangular closed U of round 1.0 mm wire 7 mm wide
- **Plausible, not from evidence:** an elliptical band 4 mm tall (the real band follows the scanned crown)
- **Plausible, not from evidence:** wires attached at the band's mesial buccal and lingual corners

## Model and FT-1

- Bounding box 17.6 × 12.1 × 4.0 mm, volume 0.1 cm³ (0.7 g in CoCr by handbook density; 0.2 g in AlSi10Mg), valid solid: True.
- **FT-1:** fits full size on T3 (112 x 51 mm, 11 mm tall), D40 (39.8 mm, 15 mm tall), D25 (24.8 mm, 15 mm tall).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 2.75 (up axis z, height 4.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 1.99 (up axis z, height 4.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 1.17 (up axis y, height 12.12 mm)
- Fine features: none flagged
- Full-size section that fits: the whole appliance at full size

## Printing it on FT-1

The appliance is about 18 x 12 x 4 mm, so it prints whole at full size on any FT-1 plate, including the D25 sleeve,
band axis vertical (the loop is then a flat overhang that needs a few supports; or print it lying on its side).
The 0.5 mm band is above FT-1's 0.40 mm near-limit line and the 1.0 mm wire is well above it. CoCr is the real
alloy; 316L or 17-4PH are FT-1 stand-ins.
