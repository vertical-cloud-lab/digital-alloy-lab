# Adler Pantheon PFR proximal body, Smooth L50 Medium (AM Ti6Al4V, K241059): reconstruction

The top of a modular proximal femoral replacement: after the upper femur is lost to revision or a tumor, it carries the femoral head on its 12/14 trunnion and sits on a Pantheon shaft or salvage stem fixed in the remaining femur.

Catalog row `adler-ortho-pantheon-proximal-femur-reconstruction-system` in [`../catalog.md`](../catalog.md). Process additive manufacturing (S1; laser or electron beam not named), material Ti6Al4V. **Fidelity C**: the 50 mm body length (S2, S1) and the 12/14 head taper (S1) are stated; the body section, neck angle and length, and the bores are estimated

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `adler-ortho-pantheon-proximal-femur-reconstruction-system.step`, `adler-ortho-pantheon-proximal-femur-reconstruction-system.stl`, [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment. STEP and STL files are in the zip on the draft release `reference-parts-medical-implants`, not in git.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Pantheon Proximal Femur Reconstruction (PFR) System 510(k) summary (K241059)](https://www.accessdata.fda.gov/cdrh_docs/pdf24/K241059.pdf) (US FDA, 2025-01-13) | US-gov public record | AM Ti6Al4V proximal body; 12/14 head taper, female conical taper for the shaft or stem, locking-screw through-hole; L50 and L70, Medium and Long |
| S2 | [FDA GUDID device record 08050880237586, Pantheon Proximal Body - Smooth - L50mm (Medium), catalog 0200320 (openFDA UDI API)](https://api.fda.gov/device/udi.json?search=identifiers.id:%2208050880237586%22) (US FDA / NLM, 2026-12) | US-gov public record | the modeled body: Smooth, L50mm, Medium, length 50 mm |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

Circle-to-ellipse loft for the body, a cylinder neck at 135 degrees and a 14-to-12 mm loft for the trunnion; distal bore and axial screw hole cut (plain CadQuery).

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `L` | 50 mm | S2 (stated): GUDID length of the Smooth L50mm (Medium) body; also S1 | exact |
| `d_distal` | 26 mm | est.: round distal end, matching a 26-30 mm shaft | +-4 |
| `w_top` | 34 mm | est.: mediolateral width of the shoulder | +-5 |
| `t_top` | 26 mm | est.: anteroposterior depth of the shoulder | +-4 |
| `neck_angle` | 135 mm | est.: neck-shaft angle, usual for proximal femoral replacements | +-5 |
| `neck_d` | 13 mm | est.: neck diameter below the trunnion | +-2 |
| `neck_len` | 22 mm | est.: neck length from the body to the taper base (Medium offset) | +-6 |
| `taper_d_base` | 14 mm | S1 (stated as 12/14): nominal large diameter of the head taper | +-0.5 |
| `taper_d_tip` | 12 mm | S1 (stated as 12/14): nominal small diameter of the head taper | +-0.5 |
| `taper_len` | 15 mm | est.: trunnion length | +-3 |
| `bore_d` | 16 mm | est.: female conical taper for the Pantheon shaft or salvage stem (drawn straight) | +-3 |
| `bore_depth` | 28 mm | est. | +-6 |
| `screw_d` | 6.5 mm | est.: axial through-hole for the locking screw | +-1.5 |

## What the evidence pins down

- AM Ti6Al4V proximal body, 50 mm long, Smooth, Medium (S1, S2)
- 12/14 head taper, female taper and locking-screw hole (S1)

## Still guessed

- body section and shape
- neck angle, length and offset
- bore and taper sizes
- any porous or textured zones on the printed body
- **Plausible, not from evidence:** round 26 mm distal end widening to a 34 x 26 mm shoulder
- **Plausible, not from evidence:** 135 degree neck with a 12/14 trunnion
- **Plausible, not from evidence:** distal bore and axial locking-screw hole
- **Plausible, not from evidence:** surface texture or porous zones not drawn

## Model and FT-1

- Bounding box 50.4 × 26.0 × 70.4 mm, volume 27.4 cm³ (None g in Ti6Al4V by handbook density; 73.3 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.44x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.423 (up axis y, height 26.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.44 (up axis y, height 26.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.286 (up axis x, height 50.4 mm)
- Fine features: none flagged
- Full-size section that fits: the distal 10.9 mm of the body (ring around the shaft taper), cut flat, fits T3 at full size

## Printing it on FT-1

The whole part does not fit FT-1 at full size; the largest scale that fits is 0.43x, on D40 (39.8 mm, 15 mm tall). Print the full-size lower-slab-11mm piece in `print/` on T3: the distal 10.9 mm of the body, cut flat, a ring around the female taper for the shaft or stem.

## Regulatory route

- Regulator: FDA 510(k) K241059 (2025-01)

## FT-1 pieces cut from this model

Cut by [`../make_print_sections.py`](../make_print_sections.py); the STL and STEP files are in the release zip, and each piece's `.json` beside its preview records the fit.

| Piece | Size (mm) | Bed | What it tests |
|---|---|---|---|
| `print/lower-slab-11mm.stl` ([preview](print/lower-slab-11mm.png)) | 27.7 x 26 x 10.8 | D40 | the distal 10.9 mm of the proximal body at full size, cut flat: a ring around the female taper for the shaft or stem |
