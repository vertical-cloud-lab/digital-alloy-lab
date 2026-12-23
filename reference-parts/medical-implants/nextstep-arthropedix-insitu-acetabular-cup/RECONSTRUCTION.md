# NextStep Arthropedix iNSitu acetabular cup 10-32-0054, 54 mm, 3-holed (AM titanium alloy, K161184): reconstruction

The cementless acetabular component of a total hip: it is pressed into the reamed acetabulum, held by bone ingrowth into its porous structured surface and optional screws, and carries the vitamin E polyethylene liner that the femoral head articulates in.

Catalog row `nextstep-arthropedix-insitu-acetabular-cup` in [`../catalog.md`](../catalog.md). Process additive manufacturing (the summaries name no machine or energy source), material titanium alloy (Ti-6Al-4V assumed). **Fidelity B**: the outer diameter of the modeled size (54 mm) is stated in its GUDID record (S4) and the holed family has three holes (S3); the wall, hole positions, liner seat and porous structure are estimates

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `nextstep-arthropedix-insitu-acetabular-cup.step`, `nextstep-arthropedix-insitu-acetabular-cup.stl`, [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment. STEP and STL files are in the zip on the draft release `reference-parts-medical-implants`, not in git.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [iNSitu Total Hip System 510(k) summary (K161184)](https://www.accessdata.fda.gov/cdrh_docs/pdf16/K161184.pdf) (US FDA, 2016-10-14) | US-gov public record | additively manufactured cups with porous structured surface, screw-hole and apical hole covers |
| S2 | [iNSitu Total Hip System 510(k) summary (K172501, added stem sizes)](https://www.accessdata.fda.gov/cdrh_docs/pdf17/K172501.pdf) (US FDA, 2017-09-21) | US-gov public record | cups additively manufactured from Ti |
| S3 | [iNSitu Total Hip System 510(k) summary (K191936, multi-holed acetabular cup)](https://www.accessdata.fda.gov/cdrh_docs/pdf19/K191936.pdf) (US FDA, 2019-08-20) | US-gov public record | cup families: solid, 3-holed and multi-holed |
| S4 | [FDA GUDID device record 10-32-0054, Acetabular Cup, Size 54, Holed, Anodized (InSitu Hip System; openFDA UDI API)](https://api.fda.gov/device/udi.json?search=brand_name:%22iNSitu%22+AND+device_description:cup&limit=100) (US FDA / NLM, 2026-12) | US-gov public record | 54 mm outer diameter of 10-32-0054 (holed series 46-68 mm) |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

Hemispherical shell at the 54 mm OD stated for 10-32-0054 (S4) with an estimated 5 mm wall (medlib.acetabular_shell), an apical hole, a liner seat band with 12 scallops, and the three screw holes of the holed family (S3) at 38 deg from the pole, 40 deg apart in azimuth; the build checks that the holes keep at least 1.5 mm of metal between them.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `od` | 54 mm | S4 GUDID 10-32-0054 (stated: Outer Diameter 54 Millimeter; Acetabular Cup, Size 54, Holed) | exact |
| `n_holes` | 3 count | S3 (stated: the holed family is 3-holed) | exact |
| `wall` | 5 mm | est.: comparable additive shells measure 5-6.4 mm overall (Trident II 4.96 mm, Delta TT 5.97 mm) | +-1 |
| `hole_polar` | 38 deg | est.: polar angle of the three holes from the pole; layout not published | +-10 |
| `hole_spread` | 40 deg | est.: azimuth between neighboring holes, grouped in the superior dome | +-20 |
| `hole_d` | 6.9 mm | est.: clearance for 6.5 mm bone screws (S1 names acetabular bone screws) | +-0.5 |
| `apex_hole_d` | 6 mm | est.: apical hole with a cover (S1 names apical hole covers); size not stated | +-1.5 |
| `rim_band` | 5 mm | est.: polyethylene liner seat at the rim | +-2 |
| `rim_taper` | 9 deg | est.: liner seat half-angle | +-3 |
| `n_scallops` | 12 count | est.: anti-rotation scallops for the polyethylene liner | +-4 |

## What the evidence pins down

- OD 54 mm (S4 GUDID 10-32-0054)
- three holes in the holed family (S3)
- additively manufactured titanium (S1, S2)

## Still guessed

- wall and porous-layer thickness
- hole positions
- apical hole size, liner seat and scallops
- the exact titanium alloy grade (the summaries say titanium alloy)
- **Plausible, not from evidence:** 5 mm wall
- **Plausible, not from evidence:** three screw holes grouped in the superior dome, at least 2.4 mm of metal between neighbors at the inner surface
- **Plausible, not from evidence:** an apical hole (it takes a cover)
- **Plausible, not from evidence:** liner seat band and anti-rotation scallops
- **Plausible, not from evidence:** porous structured surface drawn solid in the envelope

## Model and FT-1

- Bounding box 54.0 × 54.0 × 26.8 mm, volume 17.8 cm³ (None g in titanium alloy (Ti-6Al-4V assumed) by handbook density; 47.6 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.559x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.41 (up axis z, height 26.83 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.559 (up axis z, height 26.83 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.385 (up axis z, height 26.83 mm)
- Fine features: none flagged
- Full-size section that fits: the polar cap inside a 35.7 mm circle, 14.8 mm tall, fits D40 at full size

## Printing it on FT-1

The whole part does not fit FT-1 at full size; the largest scale that fits is 0.55x, on D40 (39.8 mm, 15 mm tall). Print the full-size polar cap in `print/` (`pole-cap-36mm.stl`) on D40: it carries the apical hole and the three screw holes, and shows the dome's curvature at the stated 54 mm size; the porous structure is not published, so no lattice coupon is given.

## Regulatory route

- Regulator: FDA 510(k) K161184 (2016-10)

## FT-1 pieces cut from this model

Cut by [`../make_print_sections.py`](../make_print_sections.py); the STL and STEP files are in the release zip, and each piece's `.json` beside its preview records the fit.

| Piece | Size (mm) | Bed | What it tests |
|---|---|---|---|
| `print/pole-cap-36mm.stl` ([preview](print/pole-cap-36mm.png)) | 35.7 x 35.7 x 14 | D40 | the polar cap at full size, inside a 35.7 mm circle and 14.9 mm tall: the dome's porous outer layer on the dense wall, the apical hole and the edges of the nearest screw holes |
