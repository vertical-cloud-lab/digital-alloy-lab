# implantcast EPORE XO acetabular cup, 56 mm three-hole (additive titanium, K252451): reconstruction

The cementless acetabular component of a total hip: it is pressed into the reamed acetabulum, held by bone ingrowth into its porous surface and optional screws, and carries the liner that the femoral head articulates in.

Catalog row `implantcast-epore-xo-acetabular-cup` in [`../catalog.md`](../catalog.md). Process powder bed fusion (AM; process not named), material Ti-6Al-4V. **Fidelity B**: the outer diameter of the modeled size is stated in its GUDID record (S2); wall and hole positions are estimates

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `implantcast-epore-xo-acetabular-cup.step`, `implantcast-epore-xo-acetabular-cup.stl`, [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment. STEP and STL files are in the zip on the draft release `reference-parts-medical-implants`, not in git.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [510(k) summary K252451, EPORE XO cup system](https://www.accessdata.fda.gov/cdrh_docs/pdf25/K252451.pdf) (US FDA (510(k) summary), 2026-04-24) | US-gov public record | diameters 42-72 mm, three-hole and multi-hole configurations, additive porous cup |
| S2 | [GUDID record 0220805600: EPORE XO cup cementless, Ø 56 mm / sz. D](https://api.fda.gov/device/udi.json?search=version_or_model_number:%220220805600%22) (US FDA (GUDID, via openFDA), 2026-12) | US-gov public record | the 56 mm outer diameter of the modeled size (the plain cup, not the multi-hole one) |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

Hemispherical three-hole cup at the 56 mm OD stated in GUDID (S2); wall and holes are estimates.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `od` | 56 mm | S2 GUDID 0220805600 (stated: Ø 56 mm / sz. D) | exact |
| `wall` | 5 mm | est.: comparable additive shells measure 5-6.4 mm overall | +-1 |
| `n_holes` | 3 count | S1 (three-hole configuration; multi-hole also exists) | exact |
| `hole_d` | 6.9 mm | est.: clearance for 6.5 mm bone screws | +-0.3 |
| `apex_hole_d` | 6 mm | est.: apical hole for the introducer, typical of the cup family | +-1.5 |
| `rim_band` | 5 mm | est.: liner taper seat at the rim | +-2 |
| `rim_taper` | 9 deg | est.: liner taper half-angle | +-3 |
| `n_scallops` | 0 count | est.: none modeled | +-4 |

## What the evidence pins down

- 56 mm OD of the modeled cup (S2)
- 42-72 mm size range; three-hole and multi-hole variants (S1)

## Still guessed

- wall, hole positions, alloy, lattice
- **Plausible, not from evidence:** 5 mm wall
- **Plausible, not from evidence:** three holes (the plain cup is taken to be the three-hole version)

## Model and FT-1

- Bounding box 56.0 × 56.0 × 27.8 mm, volume 19.5 cm³ (86.4 g in Ti-6Al-4V by handbook density; 52.1 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.539x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.395 (up axis z, height 27.84 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.539 (up axis z, height 27.84 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.371 (up axis z, height 27.84 mm)
- Fine features: smallest channel/hole 0.539 mm at 0.539 scale: near FT-1's resolution (< 0.8 mm, est.)
- Full-size section that fits: the polar cap inside a 35.8 mm circle, 15 mm tall, fits D40 at full size

## Printing it on FT-1

The cup does not fit FT-1 at full size. Print the polar cap as a full-size section (`print/pole-cap-36mm.stl`).

## Regulatory route

- Regulator: FDA 510(k) K252451 (2026-04-24)

## FT-1 pieces cut from this model

Cut by [`../make_print_sections.py`](../make_print_sections.py); the STL and STEP files are in the release zip, and each piece's `.json` beside its preview records the fit.

| Piece | Size (mm) | Bed | What it tests |
|---|---|---|---|
| `print/pole-cap-36mm.stl` ([preview](print/pole-cap-36mm.png)) | 35.7 x 35.7 x 13.3 | D40 | the polar cap at full size, inside a 35.7 mm circle and 14.9 mm tall: the dome's porous outer layer on the dense wall, the apical hole and the edges of the nearest screw holes |
