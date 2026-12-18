# SI-BONE iFuse-3D sacroiliac joint fusion implant, 7.0 x 45 mm (AM Ti-6Al-4V ELI, K162733): reconstruction

Placed across the sacroiliac joint through the ilium into the sacrum (usually three implants), it stabilizes the joint while bone grows into its porous surface and fenestrations to fuse it.

Catalog row `si-bone-ifuse-3d` in [`../catalog.md`](../catalog.md). Process powder bed fusion (AM; process not named in S1), material Ti-6Al-4V ELI. **Fidelity B**: the core diameter, length and porous-layer thickness are stated (S2); the triangle's exact profile, tip, cannula and fenestrations are plausible

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `si-bone-ifuse-3d.step`, `si-bone-ifuse-3d.stl`, [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment. STEP and STL files are in the zip on the draft release `reference-parts-medical-implants`, not in git.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [iFuse Implant System - iFuse-3D implant 510(k) summary](https://www.accessdata.fda.gov/cdrh_docs/pdf16/K162733.pdf) (US FDA, 2017-03-10) | US-gov public record | additively manufactured Ti-6Al-4V ELI (ASTM F136/F3001); clearance |
| S2 | [Fortifying the Bone-Implant Interface Part 2: In Vivo Evaluation of 3D-Printed and TPS-Coated Triangular Implants](https://doi.org/10.14444/4016) (MacBarb RF et al., Int J Spine Surg, 2017) | CC BY 4.0 | 7.0 mm inscribed core, 45 mm length, 0.75 mm porous layer, 60 % porosity, 300 um pores |
| S3 | [Prospective Trial of Sacroiliac Joint Fusion Using 3D-Printed Triangular Titanium Implants (SALLY)](https://doi.org/10.2147/MDER.S253741) (Patel V et al., Med Devices (Auckl), 2020) | CC BY-NC 3.0 | 51 patients, bridging 77 percent at 12 months |
| S4 | [iFuse Implant System GUDID records (openFDA UDI API)](https://api.fda.gov/device/udi.json?search=brand_name:%22iFuse%20Implant%20System%22&limit=100) (US FDA / NLM, 2026-12) | US-gov public record | outer dimension 7.0 and 10.75 mm, lengths 30-45 mm in the sample |
| S5 | [iFuse 3D Implant](https://si-bone.com/providers/solutions/ifuse/ifuse-3d) (SI-BONE, 2024) | copyrighted, cited only | 5-year trial 103 patients; FuSIon 3D porous surface |
| S6 | [openFDA 510(k) database record for K162733 (decision date, applicant, product code)](https://api.fda.gov/device/510k.json?search=k_number:%22K162733%22) (US FDA, 2026-12) | US-gov public record | decision date and applicant |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

Triangular rod around the stated 7.0 mm inscribed core, 45 mm long, with a three-plane tip taper, a central cannula and windows through each face.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `core_d` | 7 mm | S2 (stated inscribed core diameter) | exact |
| `side` | 12.1244 mm | derived: equilateral triangle around the 7.0 mm inscribed circle (S2); the triangle is assumed equilateral | +-1 |
| `length` | 45 mm | S2 (stated) | exact |
| `porous_layer` | 0.75 mm | S2 (stated) | exact |
| `cannula_d` | 2.5 mm | est.: the implant is placed over a guide pin; cannula sized for it | +-0.5 |
| `tip_len` | 8 mm | est.: tapered leading end | +-3 |
| `windows_per_face` | 3 count | est.: fenestrations through each flat face (S5 shows a fenestrated implant) | +-1 |
| `window_len` | 7 mm | est. | +-2 |

## What the evidence pins down

- 7.0 mm inscribed core and 45 mm length (S2)
- 0.75 mm porous layer at 60 % porosity, 300 um pores (S2)

## Still guessed

- fenestration count and size
- cannula diameter
- **Plausible, not from evidence:** equilateral triangle with 0.97 mm corner radius
- **Plausible, not from evidence:** tip taper
- **Plausible, not from evidence:** 2.5 mm cannula
- **Plausible, not from evidence:** three fenestrations per face
- **Plausible, not from evidence:** the porous layer is drawn solid in the envelope

## Model and FT-1

- Bounding box 10.7 × 9.5 × 45.0 mm, volume 1.6 cm³ (6.9 g in Ti-6Al-4V ELI by handbook density; 4.2 g in AlSi10Mg), valid solid: True.
- **FT-1:** fits full size on T3 (112 x 51 mm, 11 mm tall).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 1.15 (up axis y, height 9.53 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.785 (up axis x, height 10.7 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.456 (up axis x, height 10.7 mm)
- Fine features: smallest wall 0.3 mm full size: near FT-1's resolution (< 0.4 mm, est.); smallest channel/hole 0.3 mm full size: BELOW FT-1's resolution (< 0.4 mm, est.)

## Printing it on FT-1

The whole part fits FT-1 at full size on T3 (112 x 51 mm, 11 mm tall). Lay it on one flat face and print the whole implant, and the lattice coupon (0.75 mm porous layer on a 2 mm dense disc).

## Regulatory route

- Regulator: FDA 510(k) K162733 (2017-03); later K193524 (2020-03), K203110, K182983

## Lattice (representative unit cell)

The outer envelope above is the reconstruction; the porous structure is represented by one parametric unit cell, solved so its computed porosity and pore size match the sourced values (method in `../_lib/medlib.py`). It is a stand-in with the right numbers, not a copy of the maker's lattice.

![lattice](lattice.png)

- Cell type: **dodecahedron** (est.: S2 does not name the cell; a rhombic dodecahedron cell is common in powder-bed titanium implants)
- Sourced pore um: 300 (S2 (stated))
- Sourced porosity pct: 60 (S2 (stated))
- Sourced porous layer mm: 0.75 (S2 (stated))
- Modeled: cell 0.68 x 0.68 x 0.68 mm, strut 0.16 mm (cell size from the sourced pore size, strut diameter from the sourced porosity)
- Computed on the model: porosity 57.8 %, pore size 299 um (mean local thickness), largest sphere 379 um, mean void intercept 239 um
- FT-1 coupon `print/lattice-coupon.stl` (in the release zip): [8.0, 8.0, 2.75] mm, fits full size on T3 (112 x 51 mm, 11 mm tall), D40 (39.8 mm, 15 mm tall), D25 (24.8 mm, 15 mm tall); smallest wall 0.16 mm full size: BELOW FT-1's resolution (< 0.2 mm, est.); smallest channel/hole 0.299 mm full size: BELOW FT-1's resolution (< 0.4 mm, est.)

## FT-1 pieces cut from this model

Cut by [`../make_print_sections.py`](../make_print_sections.py); the STL and STEP files are in the release zip, and each piece's `.json` beside its preview records the fit.

| Piece | Size (mm) | Bed | What it tests |
|---|---|---|---|
| `print/whole-part.stl` ([preview](print/whole-part.png)) | 10.7 x 9.5 x 45 | T3 | the whole implant at full size, lying on a flat face: the triangular rod, its porous skin and cannulation |
