# SLM CoCr maxillary palatal-plate removable partial denture framework (BEGO Mediloy S-Co, TruPrint 1000; build-orientation fit study): reconstruction

A rigid palatal major connector that joins the denture's saddles across the palate and rests on the abutment teeth. S1 printed it flat and tilted, with and without stabilizing bars, and scanned its intaglio against the master model: median gaps of 136 to 238 um.

Catalog row `bego-mediloy-truprint-palatal-plate-rpd` in [`../catalog.md`](../catalog.md). Process SLM (LPBF), material CoCr. **Fidelity D**: S1 states the plate thickness (1.2 mm), the 0.5 mm peripheral bevel and that there are three occlusal rests. The outline, vault, rest sites and sizes are not stated and are estimated on a mean-size maxilla; S1's Figs. 2-3 are deviation maps and were not scaled. Most of the geometry is therefore estimated, so D.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`bego-mediloy-truprint-palatal-plate-rpd.step`](bego-mediloy-truprint-palatal-plate-rpd.step), [`bego-mediloy-truprint-palatal-plate-rpd.stl`](bego-mediloy-truprint-palatal-plate-rpd.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Effect of Framework Orientation at a Selective Laser Melting Building Platform on Removable Partial Denture Fit (Prosthesis 7(6):155)](https://doi.org/10.3390/prosthesis7060155) (Vergos VK, Theocharopoulos AL, Dimitriadis K, Yannikakis SA, 2025) | CC BY 4.0 (cited only; no figure reproduced) | Methods: palatal plate framework 1.2 mm thick (above the usual 1 mm for rigidity on removal from the plate), peripheral finishing bevel 0.5 mm wide, three occlusal rests, optional three stabilizing bars; BEGO Mediloy S-Co (10-45 um), TruPrint 1000, 10 um layers, 90 W, 500 mm/s; built flat and at 45 and 60 deg. Figs. 2-3 are deviation maps (not scaled) |
| S2 | [Wheeler's Dental Anatomy, Physiology and Occlusion, 10th ed. (mean tooth sizes, via _lib/dental.py)](https://www.elsevier.com/books/wheelers-dental-anatomy-physiology-and-occlusion/nelson/978-1-4557-2848-1) (Nelson SJ, 2015) | copyrighted, cited only | mean maxillary tooth widths used to place the abutment teeth on the arch |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. S1 states the 1.2 mm thickness. The vault is an ellipsoidal shell of that thickness (the outer ellipsoid 27 x 36 x
   14 mm semi-axes, the inner one smaller by 1.2 mm), a mean-size palate (estimated).
2. The shell is trimmed to a prism over the arch outline 5.5 mm inside the tooth centers (the gingival margin), closed
   by a straight posterior border.
3. Three 2.6 x 3.4 x 1.1 mm occlusal rests sit on both first premolars and the left first molar, each joined by a
   1.8 mm minor connector and a post to the plate border.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `thickness` | 1.2 mm | S1 Methods (stated): framework thickness 1.2 mm | +-0.05 mm |
| `bevel` | 0.5 mm | S1 Methods (stated): peripheral finishing bevel 0.5 mm wide | +-0.1 mm |
| `arch_width` | 60 mm | est.: mean maxillary arch width across the second molars, 55-62 mm (S2 tooth sizes) | +-4 mm |
| `arch_depth` | 42 mm | est.: mean maxillary arch depth | +-4 mm |
| `arch_exp` | 2.6  | est.: arch curve exponent, rounder than a parabola | +-0.4 |
| `border_inset` | 5.5 mm | est.: plate border 5.5 mm lingual to the tooth centers (at the gingival margin) | +-1.5 mm |
| `border_z` | 6 mm | est.: plate border at the gingival margin, 6 mm above the occlusal plane (mean crown height 7-8 mm) | +-1.5 mm |
| `vault_a` | 27 mm | est.: palatal vault half-width (ellipsoid semi-axis) | +-3 mm |
| `vault_b` | 36 mm | est.: palatal vault half-length (ellipsoid semi-axis) | +-4 mm |
| `vault_c` | 14 mm | est.: vault semi-height; apex about 17 mm above the occlusal plane, a mean palatal height | +-3 mm |
| `vault_zc` | 3 mm | est.: ellipsoid center height above the occlusal plane | +-2 mm |
| `rest_w` | 2.6 mm | est.: occlusal rest, mesiodistal | +-0.5 mm |
| `rest_l` | 3.4 mm | est.: occlusal rest, buccolingual | +-0.5 mm |
| `rest_t` | 1.1 mm | est.: occlusal rest thickness | +-0.2 mm |
| `minor_w` | 1.8 mm | est.: minor connector diameter | +-0.3 mm |

## What the evidence pins down

- a 1.2 mm CoCr palatal plate with three occlusal rests on a maxillary partial denture (S1)
- TruPrint 1000, 90 W, 500 mm/s, 10 um layers; built flat, or at 45 and 60 deg (S1)

## Still guessed

- plate outline, vault height, rest and minor connector sizes and sites
- the bevel's angle
- the stabilizing bars' positions
- **Plausible, not from evidence:** the ellipsoidal palatal vault and the plate outline 5.5 mm lingual to the tooth centers
- **Plausible, not from evidence:** the three rest sites (both first premolars and the left first molar)
- **Plausible, not from evidence:** rests and minor connectors, drawn as simple boxes and round posts
- **Plausible, not from evidence:** the 0.5 mm peripheral bevel is not cut into the border (it is below the model's scale and S1 gives no angle)
- **Plausible, not from evidence:** no stabilizing bars

## Model and FT-1

- Bounding box 50.1 × 38.0 × 17.0 mm, volume 1.8 cm³ (14.9 g in CoCr by handbook density; 4.8 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.686x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.647 (up axis z, height 17.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.686 (up axis z, height 17.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.399 (up axis z, height 17.0 mm)
- Fine features: none flagged
- Full-size section that fits: the plate is about 50 x 38 x 17 mm: print it whole on the T3 plate if the build height allows, or the anterior half

## Printing it on FT-1

Its thin 1.2 mm shell is well above FT-1's 0.40 mm line. The vault stands 17 mm tall, over T3's 11 mm, so print it
at about 0.68x on D40 or print the lower (anterior) half at full size; dental labs print palatal plates flat, as S1 did, or
tilted 45 deg. CoCr is the real alloy; 316L or 17-4PH are FT-1's stand-ins.
