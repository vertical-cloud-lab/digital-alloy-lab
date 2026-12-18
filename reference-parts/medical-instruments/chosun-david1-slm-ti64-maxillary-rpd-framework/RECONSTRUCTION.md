# SLM Ti-6Al-4V maxillary removable partial denture framework (palatal plate, canine rests and clasps, posterior mesh saddles; David 1.0 printer; case report): reconstruction

The metal skeleton of a maxillary partial denture: a palatal plate joins the posterior saddles and the canine rests and clasps, and acrylic and artificial teeth are added over it. S1 printed it in Ti-6Al-4V.

Catalog row `chosun-david1-slm-ti64-maxillary-rpd-framework` in [`../catalog.md`](../catalog.md). Process SLM (LPBF), material Ti-6Al-4V. **Fidelity D**: S1 states the printed mass (5.6 g) and the layout (palatal plate, cingulum rests and RPA clasps on both canines) but no dimensions. Outline, vault, saddle meshes, rests and clasps are estimated on a mean maxilla (S2 tooth sizes) and the plate thickness is tuned to the stated mass; D.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`chosun-david1-slm-ti64-maxillary-rpd-framework.step`](chosun-david1-slm-ti64-maxillary-rpd-framework.step), [`chosun-david1-slm-ti64-maxillary-rpd-framework.stl`](chosun-david1-slm-ti64-maxillary-rpd-framework.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [A case report of maxillary removable partial denture restoration using a 3D-printed titanium alloy framework (J Korean Dent Assoc 63(1):11-17)](https://doi.org/10.22974/jkda.2025.63.1.002) (Song DJ, Song JH, 2025) | CC BY-NC-ND 4.0 (cited only; no figure reproduced) | Text and Figs. 5-6: Ti-6Al-4V framework designed in 3Shape Dental System from a scanned master cast, printed on a David 1.0 (Merain Co.); palatal plate major connector with cingulum rests and RPA clasps on both canines; the Ti framework weighs 5.6 g and its CoCr twin from the same file 9.5 g. No dimensions |
| S2 | [Wheeler's Dental Anatomy, Physiology and Occlusion, 10th ed. (mean tooth sizes, via _lib/dental.py)](https://www.elsevier.com/books/wheelers-dental-anatomy-physiology-and-occlusion/nelson/978-1-4557-2848-1) (Nelson SJ, 2015) | copyrighted, cited only | mean maxillary tooth sizes used to place the canines and the saddle ridges |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. S1 gives the Ti mass (5.6 g, density 4.43 g/cm3, so about 1260 mm3) and the layout, but no dimensions.
2. The palatal plate is an ellipsoidal vault shell on a mean maxilla trimmed to an arch outline (est.), as in the
   other palatal-plate reconstructions; its thickness is tuned so the whole framework weighs 5.6 g.
3. Mesh saddles run over the posterior ridges, cingulum rests and tapered clasp arms sit on the two canines.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `mass_g` | 5.6 g | S1 text (stated): the Ti-6Al-4V framework weighs 5.6 g | +-0.1 g |
| `thickness` | 0.65 mm | est.: plate thickness tuned so that the whole framework weighs the stated 5.6 g (4.43 g/cm3); a usual Ti plate is 0.7-1.0 mm | +-0.2 mm |
| `arch_width` | 60 mm | est.: mean maxillary arch width (S2) | +-4 mm |
| `arch_depth` | 42 mm | est.: mean maxillary arch depth | +-4 mm |
| `arch_exp` | 2.6  | est.: arch curve exponent | +-0.4 |
| `border_inset` | 5.5 mm | est.: plate border 5.5 mm lingual to the tooth centers | +-1.5 mm |
| `border_z` | 6 mm | est.: plate border height above the occlusal plane | +-1.5 mm |
| `vault_a` | 27 mm | est.: palatal vault half-width | +-3 mm |
| `vault_b` | 36 mm | est.: palatal vault half-length | +-4 mm |
| `vault_c` | 14 mm | est.: vault semi-height | +-3 mm |
| `vault_zc` | 3 mm | est.: vault center height | +-2 mm |
| `saddle_w` | 8 mm | est.: retention mesh width over each posterior ridge | +-1.5 mm |
| `saddle_bar` | 1 mm | est.: mesh bar width | +-0.3 mm |
| `saddle_t` | 1.3 mm | est.: mesh bar thickness | +-0.3 mm |
| `saddle_pitch` | 5 mm | est.: mesh rung pitch | +-1.5 mm |
| `rest_w` | 2.6 mm | est.: cingulum rest width | +-0.5 mm |
| `rest_t` | 1.2 mm | est.: cingulum rest thickness | +-0.2 mm |
| `minor_w` | 1.6 mm | est.: minor connector diameter | +-0.3 mm |
| `clasp_w0` | 1.4 mm | est.: clasp arm diameter at the shoulder | +-0.2 mm |
| `clasp_w1` | 0.8 mm | est.: clasp arm diameter at the tip | +-0.2 mm |

## What the evidence pins down

- a Ti-6Al-4V framework of 5.6 g (S1), 41 % lighter than the CoCr twin (9.5 g)
- palatal plate with cingulum rests and clasps on both canines (S1)

## Still guessed

- every dimension
- the saddle meshwork pattern
- the plate's thickness and outline
- **Plausible, not from evidence:** the elliptical vault and the plate outline
- **Plausible, not from evidence:** saddle meshwork over the posterior ridges (S1 shows saddles; pattern est.)
- **Plausible, not from evidence:** round clasp arms in place of RPA half-round ones
- **Plausible, not from evidence:** rests, connectors and arms as simple bars

## Model and FT-1

- Bounding box 64.8 × 40.9 × 13.7 mm, volume 1.2 cm³ (5.5 g in Ti-6Al-4V by handbook density; 3.3 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.803x on T3 (112 x 51 mm, 11 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.803 (up axis z, height 13.7 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.532 (up axis z, height 13.7 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.321 (up axis y, height 40.86 mm)
- Fine features: none flagged
- Full-size section that fits: the plate is about 50 x 38 x 17 mm: print it at about 0.68x on D40, or its anterior half at full size

## Printing it on FT-1

The plate is well above FT-1's 0.40 mm wall line; the 0.8 mm clasp tips are near it. At about 17 mm tall it needs
D40 at about 0.68x or a half-height section on T3. Ti-6Al-4V is the real alloy; 316L or 17-4PH are stand-ins.
