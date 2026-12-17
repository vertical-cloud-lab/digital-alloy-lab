# SLM CoCr maxillary obturator removable partial denture framework (clinical case, Aramany class II defect): reconstruction

The metal skeleton of a maxillary obturator: it rests on the remaining teeth and carries acrylic that closes an opening between mouth and nose after palate cancer surgery. S1 designed it in Exocad and printed it in CoCr by SLM as part of a mostly digital workflow; the patient was satisfied at follow-up.

Catalog row `slm-cocr-maxillary-obturator-rpd-framework-saadellaoui-2024` in [`../catalog.md`](../catalog.md). Process SLM (LPBF), material CoCr. **Fidelity D**: S1 describes the framework in words (palatal plate, clasps, rests, coronal bars, a mesh saddle and a metal tutor to the velar obturator) and names the remaining teeth, but states no framework dimension; the only number, the 8 mm velar bulb extension, is acrylic. Plate, rests, clasps, mesh and tutor are drawn at typical sizes on a mean-size maxilla with the left teeth 23-27 as abutments: D. Patient-specific anatomy is not reproduced.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`slm-cocr-maxillary-obturator-rpd-framework-saadellaoui-2024.step`](slm-cocr-maxillary-obturator-rpd-framework-saadellaoui-2024.step), [`slm-cocr-maxillary-obturator-rpd-framework-saadellaoui-2024.stl`](slm-cocr-maxillary-obturator-rpd-framework-saadellaoui-2024.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Combination of CAD/CAM technologies and conventional processing in the fabrication of a maxillary obturator prosthesis: a clinical report (J Med Life 17(3):375-380)](https://doi.org/10.25122/jml-2024-0017) (Saadellaoui I, Bekri S, Labidi A, ben Yaala M, Mabrouk Y, Mansour L, 2024) | CC BY 4.0 (cited only; no figure reproduced) | Text: Aramany class II defect with a divided velum; eight maxillary teeth remain, 11 and 21-27; framework designed in Exocad and printed in CoCr by SLM: a palatal plate, clasps, increased occlusal and cingulum rests and coronal bars, a mesh saddle over the edentulous sector and the palatal defect, and a metal tutor joining the plate to the velar obturator; the velar bulb extends about 8 mm superiorly (acrylic). Figs. 3, 5, 6C show the layout but were not scaled |
| S2 | [Wheeler's Dental Anatomy, Physiology and Occlusion, 10th ed. (mean tooth sizes, via _lib/dental.py)](https://www.elsevier.com/books/wheelers-dental-anatomy-physiology-and-occlusion/nelson/978-1-4557-2848-1) (Nelson SJ, 2015) | copyrighted, cited only | mean maxillary tooth sizes and arch |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. S1 gives the layout in words and photos only. Teeth 11 and 21-27 remain, and the right side of the maxilla is the
   defect, so the model has a plate on the left and midline, and a mesh saddle on the right ridge.
2. The plate is a 1.2 mm ellipsoidal vault shell (a shallow one: S1 says the palate is flat) trimmed to an outline 5.5
   mm inside the tooth centers from the right premolars around to the left molars.
3. Rests on 23, 24, 26 and 27 take 1.8 mm minor connectors to the plate; 23 and 27 also carry a tapered circumferential
   clasp arm.
4. The right saddle is a 12 mm wide strut mesh overlapping the plate's corner.
5. The metal tutor is a 2.5 mm rod rising 8 mm (S1's bulb extension) over 20 mm behind the plate, ending in a 7 mm radius
   wire loop that stands for the frame of the velar obturator.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `velar_ext` | 8 mm | S1 Discussion (stated, 'around 8 mm'): superior extension of the velar bulb; used for the frame's rise behind the plate | +-2 mm |
| `thickness` | 1.2 mm | est.: plate thickness, as the 1.2 mm of the SLM palatal-plate RPD study (Vergos 2025); S1 gives none | +-0.2 mm |
| `arch_width` | 60 mm | est.: mean maxillary arch width (S2) | +-4 mm |
| `arch_depth` | 42 mm | est.: mean maxillary arch depth (S2) | +-4 mm |
| `arch_exp` | 2.6  | est.: arch curve exponent | +-0.4 |
| `border_inset` | 5.5 mm | est.: plate border lingual to the tooth centers | +-1.5 mm |
| `border_z` | 6 mm | est.: plate border at the gingival margin, 6 mm above the occlusal plane | +-1.5 mm |
| `vault_a` | 27 mm | est.: palatal vault half-width (flat palate per S1, so a shallow vault) | +-3 mm |
| `vault_b` | 36 mm | est.: palatal vault half-length | +-4 mm |
| `vault_c` | 9 mm | est.: vault semi-height, lower than a mean palate because S1 notes a flat palate | +-3 mm |
| `vault_zc` | 7 mm | est.: ellipsoid center height above the occlusal plane (apex 16 mm) | +-2 mm |
| `plate_from_t` | -0.45  | est.: the plate starts at the right premolar region (t = -0.45); right of that is the defect | +-0.1 |
| `rest_w` | 2.6 mm | est.: occlusal rest, mesiodistal | +-0.5 mm |
| `rest_l` | 3.4 mm | est.: occlusal rest, buccolingual | +-0.5 mm |
| `rest_t` | 1.1 mm | est.: rest thickness | +-0.2 mm |
| `minor_w` | 1.8 mm | est.: minor connector diameter | +-0.3 mm |
| `clasp_w0` | 1.4 mm | est.: clasp arm diameter at the shoulder | +-0.2 mm |
| `clasp_w1` | 0.8 mm | est.: clasp arm diameter at the tip | +-0.2 mm |
| `mesh_w` | 12 mm | est.: retention mesh width over the edentulous ridge and defect margin | +-2 mm |
| `mesh_bar` | 1.5 mm | est.: mesh strut width | +-0.3 mm |
| `mesh_t` | 0.9 mm | est.: mesh strut thickness | +-0.2 mm |
| `mesh_pitch` | 4 mm | est.: mesh rung spacing | +-0.5 mm |
| `tutor_d` | 2.5 mm | est.: metal tutor rod diameter | +-0.5 mm |
| `tutor_len` | 20 mm | est.: tutor length behind the plate, to the soft-palate region | +-5 mm |
| `ring_r` | 7 mm | est.: radius of the wire loop that carries the velar obturator | +-2 mm |
| `ring_d` | 1.8 mm | est.: loop wire diameter | +-0.3 mm |

## What the evidence pins down

- a CoCr SLM framework with a palatal plate, rests, clasps, a mesh saddle and a tutor to the velar obturator (S1)
- eight remaining maxillary teeth, 11 and 21-27 (S1)

## Still guessed

- every framework dimension
- the real plate outline, clasp types and rest sites
- build orientation and supports (not stated)
- **Plausible, not from evidence:** the plate on the left and mid palate, and the open right half where the defect is
- **Plausible, not from evidence:** the abutments (rests on 23, 24, 26, 27, clasps on 23 and 27)
- **Plausible, not from evidence:** the straight tutor rod and the circular wire loop standing in for the velar obturator's frame
- **Plausible, not from evidence:** the mesh saddle over the right ridge
- **Plausible, not from evidence:** coronal bars and cingulum rests are not drawn

## Model and FT-1

- Bounding box 71.2 × 73.1 × 24.4 mm, volume 2.1 cm³ (17.4 g in CoCr by handbook density; 5.6 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.476x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.451 (up axis z, height 24.4 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.476 (up axis z, height 24.4 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.277 (up axis z, height 24.4 mm)
- Fine features: smallest wall 0.381 mm at 0.476 scale: near FT-1's resolution (< 0.4 mm, est.)
- Full-size section that fits: the plate with its left rests and clasps at full size, or the whole frame at about 0.5x

## Printing it on FT-1

The frame is large (see the extents in the header) and taller than the T3 plate allows at full size, so print it at
about 0.5x or print the left half. Thin features (0.8 mm clasp tips, 0.9 mm mesh) are above FT-1's 0.40 mm line. CoCr is
the real alloy; 316L or 17-4PH are FT-1's stand-ins.
