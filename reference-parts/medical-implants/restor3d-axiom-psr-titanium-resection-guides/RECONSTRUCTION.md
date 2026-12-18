# restor3d Axiom PSR patient-specific tibial resection guide (typical shape; 3D-printed Ti-6Al-4V): reconstruction

Pinned onto the front of the patient's distal tibia during a total ankle replacement, it holds the saw blade on the planned cuts so the Kinos Axiom tibial component seats as planned; it is removed afterwards.

Catalog row `restor3d-axiom-psr-titanium-resection-guides` in [`../catalog.md`](../catalog.md). Process 3D printing (process not named), material Ti-6Al-4V. **Fidelity D**: each guide is patient specific and S1 gives no dimensions; the envelope is a typical total ankle tibial cutting block and the shape a plausible one

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `restor3d-axiom-psr-titanium-resection-guides.step`, `restor3d-axiom-psr-titanium-resection-guides.stl`, [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment. STEP and STL files are in the zip on the draft release `reference-parts-medical-implants`, not in git.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [510(k) summary K223326, Axiom PSR System](https://www.accessdata.fda.gov/cdrh_docs/pdf22/K223326.pdf) (US FDA (510(k) summary), 2023-03-30) | US-gov public record | 510(k) summary: patient-specific Ti-6Al-4V tibia and talus resection guides, 3D printed from the CAD plan, saw cuts made through the guide, pinned to bone; no dimensions |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

Rounded block with a concave back cut by a cylinder (the bone stand-in); a horizontal and a vertical 1.3 mm saw slot and four 2.5 mm pin holes cut through front to back.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `W` | 45 mm | est.: medial-lateral width across the front of the distal tibia (research hints) | +-10 |
| `H` | 30 mm | est.: proximal-distal height (research hints) | +-8 |
| `T` | 15 mm | est.: front-to-back thickness, deep enough to steer the blade (research hints) | +-5 |
| `slot_w` | 1.3 mm | est.: saw-blade slot for a sagittal saw blade (research hints) | +-0.2 |
| `slot_len` | 32 mm | est.: distal tibial cut slot length, about the tibial component's width | +-6 |
| `slot_z` | 6 mm | est.: height of the cut slot above the guide's distal edge | +-3 |
| `med_slot_len` | 14 mm | est.: medial malleolar cut slot length | +-5 |
| `pin_d` | 2.5 mm | est.: pin holes for 2.4 mm pins | +-0.3 |
| `bone_R` | 25 mm | est.: radius of the cylinder standing in for the anterior distal tibia surface | +-8 |
| `bone_depth` | 4 mm | est.: depth of the concave bone-matched back at its center | +-2 |

## What the evidence pins down

- patient-specific Ti-6Al-4V tibia and talus guides, printed from the plan, blade cuts through the guide, pinned to bone (S1)

## Still guessed

- every dimension
- which cuts the tibial guide carries
- the bone-matched surface
- **Plausible, not from evidence:** block size
- **Plausible, not from evidence:** slot positions and lengths
- **Plausible, not from evidence:** pin-hole layout
- **Plausible, not from evidence:** a cylinder in place of the patient's bone surface

## Model and FT-1

- Bounding box 45.0 × 15.0 × 30.0 mm, volume 16.8 cm³ (74.3 g in Ti-6Al-4V by handbook density; 44.8 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.733x on T3 (112 x 51 mm, 11 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.733 (up axis y, height 15.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.701 (up axis y, height 15.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.439 (up axis z, height 30.0 mm)
- Fine features: none flagged
- Full-size section that fits: A 10 mm slab through the horizontal saw slot, lying flat.

## Printing it on FT-1

The whole part does not fit FT-1 at full size; the largest scale that fits is 0.73x, on T3 (112 x 51 mm, 11 mm tall). Worth printing at full size: a 10 mm slab of the guide through the horizontal slot, lying on its cut face, to check the 1.3 mm slot and the pin holes.

## Regulatory route

- Regulator: FDA 510(k) K223326 (2023-03-30)

## FT-1 pieces cut from this model

Cut by [`../make_print_sections.py`](../make_print_sections.py); the STL and STEP files are in the release zip, and each piece's `.json` beside its preview records the fit.

| Piece | Size (mm) | Bed | What it tests |
|---|---|---|---|
| `print/slot-slab-10mm.stl` ([preview](print/slot-slab-10mm.png)) | 45 x 15 x 10 | T3 | a 10 mm slab of the guide through the horizontal saw slot, lying on its cut face: the 1.3 mm slot and the pin holes |
