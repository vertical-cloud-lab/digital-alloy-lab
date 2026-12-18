# Ortho Development BKS Revision Large Cone Flared, 52 mm M-L x 33 mm A-P (53 x 32.5 x 15 mm, printed Ti-6Al-4V): reconstruction

A tibial cone augment for revision knee surgery: it fills a metaphyseal bone void in the proximal tibia, bone grows into its porous body, and the BKS Revision tibial tray and stem are cemented into its opening.

Catalog row `ortho-development-bks-revision-trabecular-tibial-cone-augments` in [`../catalog.md`](../catalog.md). Process powder bed fusion (AM; material to ASTM F3001), material Ti-6Al-4V. **Fidelity B**: the length, width and height of this size are stated in GUDID (S2); the taper, flare band and wall are estimates

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `ortho-development-bks-revision-trabecular-tibial-cone-augments.step`, `ortho-development-bks-revision-trabecular-tibial-cone-augments.stl`, [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment. STEP and STL files are in the zip on the draft release `reference-parts-medical-implants`, not in git.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [510(k) summary K182085, Balanced Knee Revision System Trabecular Tibial Cone Augments](https://www.accessdata.fda.gov/cdrh_docs/pdf18/K182085.pdf) (US FDA (510(k) summary), 2018-10-31) | US-gov public record | porous trabecular cone augments in Ti-6Al-4V (F136, F3001), cemented or uncemented, supporting the tibial tray and stem |
| S2 | [GUDID records for Balanced Knee Revision System cones (openFDA UDI API)](https://api.fda.gov/device/udi.json?search=company_name:"Ortho Development"+AND+brand_name:"Balanced Knee Revision System"+AND+device_description:cone) (US FDA / NLM GUDID, 2026-12) | US-gov public record | GUDID 562-7252 Large Cone Flared 52mm M-L 33mm A-P: length 53, width 32.5, height 15 mm; 562-7752 non-flared: 52 x 31.5 x 15 mm; 13 sizes in all |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

Ruled loft through three ellipses (bottom, top of the body, flared top) minus the same loft shrunk by the wall, in plain CadQuery.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `L_top` | 53 mm | S2 (stated: GUDID 562-7252 length 53 mm, M-L) | +-0.5 |
| `W_top` | 32.5 mm | S2 (stated: GUDID 562-7252 width 32.5 mm, A-P) | +-0.5 |
| `height` | 15 mm | S2 (stated: GUDID 562-7252 height 15 mm) | +-0.5 |
| `L_body` | 52 mm | S2 (stated: the non-flared twin 562-7752 is 52 mm long), taken as the top of the body under the flare | +-0.5 |
| `W_body` | 31.5 mm | S2 (stated: the non-flared twin is 31.5 mm wide) | +-0.5 |
| `flare_h` | 2 mm | est.: height of the flared top band | +-1 |
| `taper` | 1 mm | est.: the body narrows by 1 mm per side from the flare down to the bottom | +-1 |
| `wall` | 4.5 mm | est.: porous wall, leaving an oval opening for the stem and keel | +-1.5 |

## What the evidence pins down

- 53 x 32.5 x 15 mm (S2, 562-7252)
- the non-flared twin is 52 x 31.5 x 15 mm, which sets the flare at about 0.5 mm per side (S2)
- 13 sizes: central, small and large (flared or not) cones (S2)

## Still guessed

- the taper and the shape of the flare
- the opening and the wall
- pore size and porosity
- **Plausible, not from evidence:** 1 mm per side taper toward the bottom
- **Plausible, not from evidence:** 2 mm flared top band
- **Plausible, not from evidence:** 4.5 mm wall
- **Plausible, not from evidence:** the porous body is drawn solid

## Model and FT-1

- Bounding box 53.0 × 32.5 × 15.0 mm, volume 7.7 cm³ (34.1 g in Ti-6Al-4V by handbook density; 20.6 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.733x on T3 (112 x 51 mm, 11 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.733 (up axis z, height 15.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.675 (up axis z, height 15.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.393 (up axis z, height 15.0 mm)
- Fine features: none flagged
- Full-size section that fits: the top 11 mm of the cone (about 53 x 32.5 x 11 mm, with the flare) fits T3 at full size

## Printing it on FT-1

The whole part does not fit FT-1 at full size; the largest scale that fits is 0.73x, on T3 (112 x 51 mm, 11 mm tall). Worth printing at full size: the top 11 mm of the cone (the flared band and most of the body), laid flared end down.

## Regulatory route

- Regulator: FDA 510(k) K182085 (2018-10-31)

## FT-1 pieces cut from this model

Cut by [`../make_print_sections.py`](../make_print_sections.py); the STL and STEP files are in the release zip, and each piece's `.json` beside its preview records the fit.

| Piece | Size (mm) | Bed | What it tests |
|---|---|---|---|
| `print/lower-slab-11mm.stl` ([preview](print/lower-slab-11mm.png)) | 51.7 x 31.2 x 10.8 | T3 | the augment's lower 10.9 mm at full size, cut flat: its porous walls and the central cone opening |
