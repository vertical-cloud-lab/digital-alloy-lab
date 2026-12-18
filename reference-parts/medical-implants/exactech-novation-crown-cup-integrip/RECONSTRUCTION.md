# Exactech Novation Crown Cup with InteGrip 186-01-54, 54 mm cluster-hole shell, size group 2 (additive titanium, K102975): reconstruction

The cementless acetabular component of a total hip: it is pressed into the reamed acetabulum, held by bone ingrowth into its porous surface and optional screws, and carries the liner that the femoral head articulates in.

Catalog row `exactech-novation-crown-cup-integrip` in [`../catalog.md`](../catalog.md). Process powder bed fusion (AM; S2 implies EBM), material Ti-6Al-4V. **Fidelity B**: the outer diameter of the modeled size (54 mm) is stated in its GUDID record (S4, 186-01-54); the wall, hole cluster, rim and liner taper are estimates for the class

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `exactech-novation-crown-cup-integrip.step`, `exactech-novation-crown-cup-integrip.stl`, [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment. STEP and STL files are in the zip on the draft release `reference-parts-medical-implants`, not in git.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [510(k) summary K102975, Novation Crown Cup with InteGrip Acetabular Shell, Cluster-Hole](https://www.accessdata.fda.gov/cdrh_docs/pdf10/K102975.pdf) (US FDA (510(k) summary), 2010-11-05) | US-gov public record | additive titanium alloy (ISO 5832-3), cluster-hole shell |
| S2 | [510(k) summary K112898, Delta TT cups (cross-reference to Exactech EBM)](https://www.accessdata.fda.gov/cdrh_docs/pdf11/K112898.pdf) (US FDA (510(k) summary), 2012-12-21) | US-gov public record | Lima's summary says its EBM technique equals this device's |
| S3 | [510(k) summary K140669 (cross-reference)](https://www.accessdata.fda.gov/cdrh_docs/pdf14/K140669.pdf) (US FDA (510(k) summary), 2014-12-11) | US-gov public record | cross-reference |
| S4 | [GUDID record 186-01-54: Novation, Group 2; Outer Diameter=54 Millimeter](https://api.fda.gov/device/udi.json?search=version_or_model_number:%22186-01-54%22) (US FDA (GUDID, via openFDA), 2026-12) | US-gov public record | outer diameter of the modeled size (54 mm, size group 2); filed under K102975, the 510(k) of the Novation Crown Cup with InteGrip cluster-hole shell (the series 186-01-48 to 186-01-68 runs 48-68 mm) |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

Hemispherical shell at the 54 mm OD stated for 186-01-54 (S4); wall, rim and holes are estimates for the class, and the porous exterior is drawn solid. Five radial holes on one arc 45 deg from the pole, 36 deg apart; the build checks that neighbors keep at least 1.5 mm of metal between them at the inner surface.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `od` | 54 mm | S4 GUDID 186-01-54 (stated: Outer Diameter=54 Millimeter, Group 2) | exact |
| `wall` | 5 mm | est.: comparable additive shells measure 5-6.4 mm overall | +-1 |
| `n_holes` | 5 count | est.: cluster-hole shell, five holes on the superior side | +-2 |
| `hole_polar` | 45 deg | est.: the cluster sits on one arc 45 deg from the pole; layout not published | +-10 |
| `hole_step` | 36 deg | est.: azimuth step between neighboring holes, which leaves about 2.7 mm of metal between them at the inner surface | +-6 |
| `hole_d` | 6.9 mm | est.: clearance for 6.5 mm bone screws | +-0.3 |
| `apex_hole_d` | 6 mm | est.: apical hole for the introducer, typical of the cup family | +-1.5 |
| `rim_band` | 5 mm | est.: liner taper seat at the rim | +-2 |
| `rim_taper` | 9 deg | est.: liner taper half-angle | +-3 |
| `n_scallops` | 12 count | est.: anti-rotation scallops for the liner | +-4 |

## What the evidence pins down

- OD 54 mm (S4 GUDID 186-01-54: Outer Diameter=54 Millimeter, Group 2)
- additive titanium alloy, cluster-hole design (S1)

## Still guessed

- wall, rim band and liner taper
- hole count and positions of the cluster
- porous structure
- **Plausible, not from evidence:** 5 mm wall
- **Plausible, not from evidence:** five cluster holes on one arc, 36 deg apart, with about 2.7 mm of metal between neighbors at the inner surface
- **Plausible, not from evidence:** liner taper band and scallops

## Model and FT-1

- Bounding box 54.0 × 54.0 × 26.8 mm, volume 17.4 cm³ (77.3 g in Ti-6Al-4V by handbook density; 46.6 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.559x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.41 (up axis z, height 26.83 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.559 (up axis z, height 26.83 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.385 (up axis z, height 26.83 mm)
- Fine features: smallest channel/hole 0.559 mm at 0.559 scale: near FT-1's resolution (< 0.8 mm, est.)
- Full-size section that fits: the polar cap inside a 35.8 mm circle, 15 mm tall, fits D40 at full size

## Printing it on FT-1

The shell does not fit FT-1 at full size. Print the polar cap as a full-size section (`print/pole-cap-36mm.stl`).

## Regulatory route

- Regulator: FDA 510(k) K102975 (2010-11-05)

## FT-1 pieces cut from this model

Cut by [`../make_print_sections.py`](../make_print_sections.py); the STL and STEP files are in the release zip, and each piece's `.json` beside its preview records the fit.

| Piece | Size (mm) | Bed | What it tests |
|---|---|---|---|
| `print/pole-cap-36mm.stl` ([preview](print/pole-cap-36mm.png)) | 35.7 x 35.7 x 14 | D40 | the polar cap at full size, inside a 35.7 mm circle and 14.9 mm tall: the dome's porous outer layer on the dense wall, the apical hole and the edges of the nearest screw holes |
