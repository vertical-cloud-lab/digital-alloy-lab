# Eminent Spine 3D Titanium pedicle screw, 6.5 x 45 mm (Ti-6Al-4V ELI per ASTM F3001): reconstruction

Driven through the pedicle into the vertebral body; its head sits in a polyaxial tulip that clamps a rod, so a set of screws and rods holds the vertebrae still while a fusion heals.

Catalog row `eminent-spine-3d-titanium-pedicle-screw` in [`../catalog.md`](../catalog.md). Process powder bed fusion (screw to ASTM F3001), material Ti-6Al-4V ELI (ASTM F3001). **Fidelity B**: the diameter and length are stated size options (S1); thread, head and cannula are estimates

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `eminent-spine-3d-titanium-pedicle-screw.step`, `eminent-spine-3d-titanium-pedicle-screw.stl`, [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment. STEP and STL files are in the zip on the draft release `reference-parts-medical-implants`, not in git.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Eminent Spine 3D Titanium Pedicle Screw System 510(k) summary (K241663)](https://www.accessdata.fda.gov/cdrh_docs/pdf24/K241663.pdf) (US FDA, 2025-04-28) | US-gov public record | materials and sizes |
| S2 | [openFDA 510(k) database record for K241663 (decision date, applicant, product code)](https://api.fda.gov/device/510k.json?search=k_number:%22K241663%22) (US FDA, 2026-12) | US-gov public record | decision date and applicant |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

`medlib.threaded_si_screw` (ring-tooth thread, tip, optional fenestrations) with a neck and a spherical head added, a hex drive cut into the head and a cannula through the whole screw.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `d` | 6.5 mm | S1 (stated sizes 6.0-8.0 mm; 6.5 chosen) | exact |
| `L` | 45 mm | S1 (stated 40-60 mm in 5 mm steps; 45 chosen) | exact |
| `pitch` | 2.6 mm | est.: thread pitch | +-0.5 |
| `tip` | 5 mm | est.: tapered tip length | +-2 |
| `cannula` | 2.4 mm | est.: guidewire cannula | +-0.4 |
| `fen_n` | 0 count | est.: cross fenestrations near the tip | +-2 |
| `fen_d` | 1.8 mm | est. | +-0.4 |
| `head_d` | 8 mm | est.: spherical head that seats in the polyaxial tulip | +-1 |
| `neck_d` | 4.5 mm | est. | +-0.5 |
| `drive_af` | 3.5 mm | est.: hex drive across flats | +-0.5 |

## What the evidence pins down

- 6.5 mm diameter and 45 mm length are offered sizes; screws are cannulated and polyaxial (S1)
- screw of Ti6Al4V ELI per ASTM F3001 (S1)

## Still guessed

- thread pitch and form
- head size and drive
- whether the thread is porous
- **Plausible, not from evidence:** ring teeth stand in for the helical thread
- **Plausible, not from evidence:** tapered tip
- **Plausible, not from evidence:** spherical head with a flat top and hex drive
- **Plausible, not from evidence:** cannula
- **Plausible, not from evidence:** the tulip, set screw and rod are machined and not modeled

## Model and FT-1

- Bounding box 8.0 × 8.0 × 52.3 mm, volume 1.1 cm³ (None g in Ti-6Al-4V ELI (ASTM F3001) by handbook density; 2.9 g in AlSi10Mg), valid solid: True.
- **FT-1:** fits full size on T3 (112 x 51 mm, 11 mm tall).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 1.38 (up axis y, height 7.99 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.682 (up axis y, height 7.99 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.396 (up axis y, height 7.99 mm)
- Fine features: none flagged

## Printing it on FT-1

The whole part fits FT-1 at full size on T3 (112 x 51 mm, 11 mm tall). Print it lying on its side; the thread teeth, the cannula and the head are the features to check.

## Regulatory route

- Regulator: FDA 510(k) K241663 (2025-04)
