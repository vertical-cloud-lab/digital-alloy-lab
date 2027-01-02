# Exactech Vantage 3D+ tibial plate 03-PML-10-0001, size 1 left, 25 x 33 mm, 10 mm cage (AM Ti-6Al-4V ELI): reconstruction

The tibial half of a total ankle replacement: it sits on the cut end of the tibia with its cage in the bone and holds the polyethylene bearing that slides on the talar component.

Catalog row `exactech-vantage-3d-tibial-plates` in [`../catalog.md`](../catalog.md). Process additive manufacturing (process not named), material Ti-6Al-4V ELI. **Fidelity B**: width, length and cage height are one GUDID record's stated size (S2); the outline's taper, the plate thickness, the cage's diameter and windows and the bearing rails are estimates

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `exactech-vantage-3d-tibial-plates.step`, `exactech-vantage-3d-tibial-plates.stl`, [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment. STEP and STL files are in the zip on the draft release `reference-parts-medical-implants`, not in git.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [510(k) summary K230717, Exactech Vantage Total Ankle System (3D and 3D+ Tibial Plates, locking clips)](https://www.accessdata.fda.gov/cdrh_docs/pdf23/K230717.pdf) (US FDA (510(k) summary), 2023-10-12) | US-gov public record | 510(k) summary: AM tibial plates (Ti-6Al-4V ELI per ASTM F3001 or F136) with a porous bone interface and a central cage; locking clip for the bearing |
| S2 | [GUDID records for Vantage (openFDA UDI API)](https://api.fda.gov/device/udi.json?search=brand_name:"Vantage") (US FDA / NLM GUDID, 2026-12) | US-gov public record | GUDID 03-PML-10-0001 (3D+ Tibia, Left, Size 1): width 25 mm, length 33 mm, 10 mm cage height; the brand's other records list sizes 1-6 and cage heights 10-30 mm |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

Trapezoidal plate extruded down from the bone face with rounded corners; a hollow cylindrical cage with four windows rises from the bone face; two rails and a posterior stop underneath hold the bearing.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `W` | 25 mm | S2 GUDID 03-PML-10-0001 (stated width 25 mm, medial-lateral at the front) | exact |
| `L` | 33 mm | S2 GUDID 03-PML-10-0001 (stated length 33 mm, anterior-posterior) | exact |
| `cage_h` | 10 mm | S2 GUDID 03-PML-10-0001 (stated 10 mm cage height), above the bone face | exact |
| `W_post` | 21 mm | est.: the plate narrows toward the back, like the talar dome it covers | +-2 |
| `t` | 4 mm | est.: plate thickness (research hints) | +-1 |
| `corner_r` | 3 mm | est. | +-1.5 |
| `cage_od` | 12 mm | est.: cage diameter (research hints 10 +-3; GUDID lists 12-13 mm reamers, read as est.) | +-3 |
| `cage_wall` | 2 mm | est.: cage wall | +-0.5 |
| `win_w` | 4 mm | est.: four windows through the cage wall | +-1.5 |
| `rail_h` | 1.5 mm | est.: rails under the plate that hold the bearing | +-0.5 |
| `rail_w` | 2 mm | est. | +-0.5 |

## What the evidence pins down

- 25 x 33 mm, 10 mm cage height, size 1 left (S2)
- printed plate with a porous bone interface and a central cage, bearing held by a locking clip (S1)

## Still guessed

- outline taper
- plate thickness
- cage diameter and windows
- the bearing lock
- GUDID also lists a peripheral peg punch, so the plate may carry small pegs that are not modeled
- **Plausible, not from evidence:** trapezoidal outline
- **Plausible, not from evidence:** 4 mm plate
- **Plausible, not from evidence:** 12 mm hollow cage with four windows
- **Plausible, not from evidence:** bearing rails and stop
- **Plausible, not from evidence:** the porous bone face is drawn solid in the envelope

## Model and FT-1

- Bounding box 25.0 × 33.0 × 15.5 mm, volume 3.7 cm³ (16.4 g in Ti-6Al-4V ELI by handbook density; 9.9 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.942x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.71 (up axis z, height 15.49 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.942 (up axis z, height 15.49 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.6 (up axis x, height 25.0 mm)
- Fine features: none flagged
- Full-size section that fits: The plate with the cage cut 5 mm above the bone face, rails down.

## Printing it on FT-1

The whole part does not fit FT-1 at full size; the largest scale that fits is 0.94x, on D40 (39.8 mm, 15 mm tall). Worth printing at full size: the plate with the cage cut 5 mm above the bone face, on T3 with its bearing rails down on the build plate.

## Regulatory route

- Regulator: FDA 510(k) K230717 (2023-10-12)

## FT-1 pieces cut from this model

Cut by [`../make_print_sections.py`](../make_print_sections.py); the STL and STEP files are in the release zip, and each piece's `.json` beside its preview records the fit.

| Piece | Size (mm) | Bed | What it tests |
|---|---|---|---|
| `print/plate-and-cage-root-11mm.stl` ([preview](print/plate-and-cage-root-11mm.png)) | 25 x 33 x 10.5 | T3 | the tibial plate at full size with the first 5 mm of its central cage, bearing rails down: the plate's porous bone face and the cage's windows |
