# Auxano INTREPED Intraosseous Fusion Device, 9 x 15 mm (hollow, fenestrated, Ti-6Al-4V F3001): reconstruction

A short hollow threaded titanium dowel screwed across a foot or ankle joint or fracture; bone graft packed inside grows out through the windows to fuse the bones.

Catalog row `auxano-intreped-intraosseous-fusion-device` in [`../catalog.md`](../catalog.md). Process additive manufacturing (ASTM F3001; process not named), material Ti-6Al-4V. **Fidelity B**: the diameter and length are stated for this size; the thread, core and window sizes are estimates

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `auxano-intreped-intraosseous-fusion-device.step`, `auxano-intreped-intraosseous-fusion-device.stl`, [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment. STEP and STL files are in the zip on the draft release `reference-parts-medical-implants`, not in git.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Intraosseous Fusion Device System 510(k) summary (K231649)](https://www.accessdata.fda.gov/cdrh_docs/pdf23/K231649.pdf) (US FDA (applicant Auxano Medical LLC), 2023-09-29) | US-gov public record | 510(k) summary: hollow, fenestrated, interrupted thread, diameters and lengths, F136 and F3001 |
| S2 | [openFDA GUDID: INTREPED, Intraosseous Fusion Device implants (K231649), e.g. 01-10915 INTREPED 09x15 implant (DI 00850055649040)](https://api.fda.gov/device/udi.json?search=company_name:Auxano&limit=100) (US FDA / openFDA, 2024-03-13) | US-gov public record | GUDID record 01-10915, INTREPED 09x15 implant |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

A sawtooth profile around a hollow core revolved about the axis (ring teeth stand in for the helical thread), then three flats cut through the teeth, four slot windows through the wall and two drive notches in the trailing end.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `D` | 9 mm | S1, S2 (stated): 9 mm diameter (09x15 implant) | 0 |
| `L` | 15 mm | S1, S2 (stated): 15 mm length (09x15 implant) | 0 |
| `thread_depth` | 0.9 mm | est.: thread depth | +-0.3 |
| `pitch` | 2 mm | est.: thread pitch | +-0.5 |
| `bore` | 4.8 mm | est.: hollow core for bone graft | +-1 |
| `n_flutes` | 3 count | est.: axial cuts that interrupt the thread | +-1 |
| `flute_w` | 1.6 mm | est.: width of each thread interruption | +-0.5 |
| `fen_w` | 2 mm | est.: fenestration width | +-0.5 |
| `fen_len` | 6 mm | est.: fenestration length along the axis | +-2 |
| `n_fen` | 4 count | est.: fenestrations around the wall | +-2 |
| `lead_chamfer` | 1.5 mm | est.: lead-in taper at the leading end | +-0.5 |

## What the evidence pins down

- 9 mm diameter, 15 mm length (S1, S2)
- hollow, fenestrated, interrupted external thread (S1)
- Ti-6Al-4V to ASTM F136 and F3001 (S1)

## Still guessed

- thread pitch, depth and form
- core diameter
- number, size and shape of the windows
- drive feature
- which sizes are printed (S1 lists F136 and F3001)
- **Plausible, not from evidence:** ring teeth for the helical thread, cut by three flats to interrupt it
- **Plausible, not from evidence:** four slot windows into the hollow core
- **Plausible, not from evidence:** two drive notches at the trailing end

## Model and FT-1

- Bounding box 9.0 × 8.9 × 15.0 mm, volume 0.3 cm³ (1.5 g in Ti-6Al-4V by handbook density; 0.9 g in AlSi10Mg), valid solid: True.
- **FT-1:** fits full size on T3 (112 x 51 mm, 11 mm tall), D40 (39.8 mm, 15 mm tall), D25 (24.8 mm, 15 mm tall).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 1.23 (up axis y, height 8.93 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 1.68 (up axis y, height 8.93 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 1.29 (up axis x, height 9.0 mm)
- Fine features: none flagged
- Full-size section that fits: Half section along the axis through two windows.

## Printing it on FT-1

The whole part fits FT-1 at full size on T3 (112 x 51 mm, 11 mm tall) and D40 (39.8 mm, 15 mm tall) and D25 (24.8 mm, 15 mm tall). Print it standing on its leading end; the thread teeth and window edges are near the smallest feature FT-1 resolves, so check them under a loupe.

## Regulatory route

- Regulator: FDA 510(k) K231649 (2023-09)
