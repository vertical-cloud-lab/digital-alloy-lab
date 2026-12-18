# Stryker ReUnion RSA additively manufactured glenoid baseplate, 28 mm (Tritanium, K210861): reconstruction

Fixed to the prepared glenoid with a locking center screw and peripheral locking screws, it carries the glenosphere of a reverse shoulder replacement; bone grows into its porous Tritanium back face.

Catalog row `stryker-reunion-rsa-am-glenoid-baseplate` in [`../catalog.md`](../catalog.md). Process Laser Rapid Manufacturing (laser powder bed fusion, Tritanium), material titanium alloy (Tritanium; Ti-6Al-4V assumed). **Fidelity C**: no dimension of the AM baseplate is published; its 28 mm diameter is taken from the earlier ReUnion baseplate's GUDID record (S3), and thickness, post, screw holes and taper are estimates

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `stryker-reunion-rsa-am-glenoid-baseplate.step`, `stryker-reunion-rsa-am-glenoid-baseplate.stl`, [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment. STEP and STL files are in the zip on the draft release `reference-parts-medical-implants`, not in git.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [ReUnion RFX, RSA and TSA Systems 510(k) summary, additively manufactured RSA Baseplate (K210861)](https://www.accessdata.fda.gov/cdrh_docs/pdf21/K210861.pdf) (US FDA, 2021-09-03) | US-gov public record | additively manufactured (LRM, Tritanium) solid and porous baseplate; locking center and peripheral screws |
| S2 | [FDA GUDID device record 5572-2802, REUNION Glenoid Baseplate (openFDA UDI API)](https://api.fda.gov/device/udi.json?search=brand_name:%22ReUnion%22+AND+device_description:baseplate&limit=100) (US FDA / NLM, 2026-12) | US-gov public record | the AM-era baseplate record 5572-2802 (no size) |
| S3 | [FDA GUDID device record 5572-2800, REUNION BASEPLATE (openFDA UDI API)](https://api.fda.gov/device/udi.json?search=brand_name:%22ReUnion%22+AND+device_description:baseplate&limit=100) (US FDA / NLM, 2026-12) | US-gov public record | 28.0 mm diameter of the earlier baseplate 5572-2800 |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

A 28 mm disc (the earlier baseplate's stated diameter) with a glenosphere taper recess and four peripheral screw holes, fused to a hollow central post whose bore takes the locking center screw.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `plate_d` | 28 mm | S3 GUDID 5572-2800 (stated for the earlier baseplate: Diameter 28.0 Millimeter); assumed kept by the AM version | +-2 |
| `plate_t` | 4.5 mm | est.: baseplate thickness including the porous back face | +-1.5 |
| `post_len` | 11 mm | est.: hollow central post that guides the locking center screw | +-4 |
| `post_d` | 10 mm | est. | +-2 |
| `center_bore_d` | 6.8 mm | est.: clearance for the locking center screw (S1 names it, not its size) | +-1 |
| `taper_d` | 11 mm | est.: mouth of the taper recess that takes the glenosphere | +-1.5 |
| `taper_depth` | 2.5 mm | est. | +-1 |
| `screw_n` | 4 count | est.: four peripheral locking screw holes (S1 names the screws, not their count) | +-1 |
| `hole_d` | 5 mm | est.: clearance for the peripheral locking screws | +-0.5 |
| `hole_pcd` | 19.5 mm | est.: pitch circle of the peripheral holes | +-2 |

## What the evidence pins down

- additively manufactured, solid and porous Tritanium built together (S1)
- locking center and peripheral screws (S1)
- 28 mm diameter of the earlier ReUnion baseplate (S3)

## Still guessed

- whether the AM baseplate kept the 28 mm diameter
- thickness
- post size and length
- screw hole count and pattern
- taper
- porous layer
- **Plausible, not from evidence:** 4.5 mm plate
- **Plausible, not from evidence:** a hollow 10 mm central post, 11 mm long, for the locking center screw
- **Plausible, not from evidence:** four 5.0 mm peripheral locking screw holes on a 19.5 mm circle
- **Plausible, not from evidence:** a taper recess for the glenosphere
- **Plausible, not from evidence:** the porous Tritanium back face is drawn solid

## Model and FT-1

- Bounding box 28.0 × 28.0 × 15.5 mm, volume 2.6 cm³ (None g in titanium alloy (Tritanium; Ti-6Al-4V assumed) by handbook density; 6.9 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.968x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.71 (up axis z, height 15.5 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.968 (up axis z, height 15.5 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.743 (up axis z, height 15.5 mm)
- Fine features: none flagged
- Full-size section that fits: the plate and the first 10.2 mm of the post, 14.8 mm tall, fit D40 at full size

## Printing it on FT-1

The whole part does not fit FT-1 at full size; the largest scale that fits is 0.96x, on D40 (39.8 mm, 15 mm tall). Print the full-size piece in `print/` on D40, plate down: the whole 28 mm plate and the first 10.2 mm of the hollow post.

## Regulatory route

- Regulator: FDA 510(k) K210861 (2021-09)

## FT-1 pieces cut from this model

Cut by [`../make_print_sections.py`](../make_print_sections.py); the STL and STEP files are in the release zip, and each piece's `.json` beside its preview records the fit.

| Piece | Size (mm) | Bed | What it tests |
|---|---|---|---|
| `print/plate-and-post-15mm.stl` ([preview](print/plate-and-post-15mm.png)) | 28 x 28 x 14.7 | D40 | the whole 28 mm plate and the first 10.2 mm of the hollow central post at full size, plate down: the screw holes, taper recess and post |
