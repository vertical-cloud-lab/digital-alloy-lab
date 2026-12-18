# MedCAD AccuPlan titanium mandibular resection guide (typical shape; AM Ti-6Al-4V ELI): reconstruction

Screwed onto the patient's jaw (or, in the AccuStride version, a foot or ankle bone) during surgery, it guides the saw along the planned resection cuts so the reconstruction plate and graft fit as planned, then is removed.

Catalog row `medcad-accuplan-accustride-titanium-psi-guides` in [`../catalog.md`](../catalog.md). Process additive manufacturing (process not named), material Ti-6Al-4V ELI. **Fidelity D**: each guide is patient specific and the sources give no dimensions; the envelope is a typical mandibular resection guide and the shape a plausible one

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `medcad-accuplan-accustride-titanium-psi-guides.step`, `medcad-accuplan-accustride-titanium-psi-guides.stl`, [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment. STEP and STL files are in the zip on the draft release `reference-parts-medical-implants`, not in git.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [510(k) summary K223024, MedCAD AccuPlan System](https://www.accessdata.fda.gov/cdrh_docs/pdf22/K223024.pdf) (US FDA (510(k) summary), 2023-03-07) | US-gov public record | 510(k) summary K223024: AM Ti-6Al-4V ELI cutting and drilling guides for maxillofacial and graft bone; cutting and drilling only through titanium guides |
| S2 | [510(k) summary K223421, MedCAD AccuPlan Orthopedics System](https://www.accessdata.fda.gov/cdrh_docs/pdf22/K223421.pdf) (US FDA (510(k) summary), 2023-09-20) | US-gov public record | 510(k) summary K223421: the same titanium guide outputs for orthopedic osteotomies |
| S3 | [510(k) summary K241811, MedCAD AccuStride System](https://www.accessdata.fda.gov/cdrh_docs/pdf24/K241811.pdf) (US FDA (510(k) summary), 2025-03-13) | US-gov public record | 510(k) summary K241811: foot and ankle guides, Ti-6Al-4V ELI, AM equipment |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

A strip on a 40 mm plan arc with a lip under the bone's lower border, two flanges with radial 1.0 mm slots that stop below the top band so the guide stays one piece, and radial screw holes beyond each slot.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `L` | 45 mm | est.: arc length along the mandible body (research hints) | +-15 |
| `H` | 15 mm | est.: height on the outer face of the mandible (research hints) | +-5 |
| `t` | 2 mm | est.: guide thickness (research hints) | +-1 |
| `Rm` | 40 mm | est.: plan radius of the mandible's outer face, standing in for the patient's bone | +-15 |
| `lip` | 9 mm | est.: how far the lip reaches under the lower border (about the mandible's thickness) | +-3 |
| `slot_w` | 1 mm | est.: slot for a thin maxillofacial saw blade (research hints) | +-0.3 |
| `slot_top` | 12 mm | est.: the slots stop 3 mm below the top edge, whose band keeps the guide in one piece | +-2 |
| `seg` | 24 mm | est.: resected segment length between the two cuts | +-10 |
| `flange_w` | 5 mm | est.: flange width along the bone | +-2 |
| `flange_h` | 3 mm | est.: flange standing out from the guide (guides the blade's depth) | +-1.5 |
| `hole_d` | 1.6 mm | est.: screw holes for 1.5-2.0 mm screws | +-0.3 |

## What the evidence pins down

- patient-specific AM Ti-6Al-4V ELI cutting and drilling guides from the surgeon-approved plan, for maxillofacial bone (S1) and orthopedic and foot and ankle osteotomies (S2, S3)

## Still guessed

- every dimension and the layout of slots and holes
- **Plausible, not from evidence:** mandibular guide chosen as the representative
- **Plausible, not from evidence:** arc-shaped strip with a lip under the lower border
- **Plausible, not from evidence:** two flanged slots 24 mm apart
- **Plausible, not from evidence:** four screw holes
- **Plausible, not from evidence:** an arc in place of the patient's bone surface

## Model and FT-1

- Bounding box 44.8 × 17.5 × 17.0 mm, volume 2.6 cm³ (11.7 g in Ti-6Al-4V ELI by handbook density; 7.1 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.799x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.647 (up axis z, height 17.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.799 (up axis z, height 17.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.464 (up axis z, height 17.0 mm)
- Fine features: smallest channel/hole 0.799 mm at 0.799 scale: near FT-1's resolution (< 0.8 mm, est.)
- Full-size section that fits: One flanged slot with 10 mm of strip either side, above the lip, standing on the flange.

## Printing it on FT-1

The whole part does not fit FT-1 at full size; the largest scale that fits is 0.79x, on D40 (39.8 mm, 15 mm tall). Worth printing at full size: one flanged slot with about 10 mm of strip on each side, cut off just above the lip and standing on the flange's outer face, to check that the 1.0 mm slot stays open.

## Regulatory route

- Regulator: FDA 510(k) K223024 (2023-03-07); K223421 (2023-09-20); K241811 (2025-03-13)

## FT-1 pieces cut from this model

Cut by [`../make_print_sections.py`](../make_print_sections.py); the STL and STEP files are in the release zip, and each piece's `.json` beside its preview records the fit.

| Piece | Size (mm) | Bed | What it tests |
|---|---|---|---|
| `print/one-slot-15mm.stl` ([preview](print/one-slot-15mm.png)) | 20.4 x 9.9 x 14.9 | D40 | one flanged saw slot with about 10 mm of strip on each side, cut off just above the lip: checks that the 1.0 mm slot stays open |
