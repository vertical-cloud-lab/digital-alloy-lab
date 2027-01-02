# Allumin8 A8 INTEGR8 porous pedicle screw, 5.5 x 50 mm (AM Ti-6Al-4V ELI, ASTM F3001): reconstruction

Driven through the pedicle into the vertebral body; its head sits in a polyaxial tulip that clamps a rod, so a set of screws and rods holds the vertebrae still while a fusion heals.

Catalog row `allumin8-a8-integr8-porous-pedicle-screw` in [`../catalog.md`](../catalog.md). Process powder bed fusion (porous AM screw, ASTM F3001), material Ti-6Al-4V ELI (ASTM F3001). **Fidelity B**: diameter and length are stated in the GUDID record (S2); thread, head and porous zone are estimates

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `allumin8-a8-integr8-porous-pedicle-screw.step`, `allumin8-a8-integr8-porous-pedicle-screw.stl`, [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment. STEP and STL files are in the zip on the draft release `reference-parts-medical-implants`, not in git.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [A8 INTEGR8 Porous Pedicle Screw System 510(k) summary (K242827)](https://www.accessdata.fda.gov/cdrh_docs/pdf24/K242827.pdf) (US FDA, 2025-10-20) | US-gov public record | process and material |
| S2 | [FDA GUDID device record A8-55-0050-1, A8 INTEGR8 Cannulated Fenestrated Porous Pedicle Screw Ø5.5x50mm (openFDA UDI API)](https://api.fda.gov/device/udi.json?search=version_or_model_number:%22A8-55-0050-1%22) (US FDA / NLM, 2026-12) | US-gov public record | sizes |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

`medlib.threaded_si_screw` (ring-tooth thread, tip, optional fenestrations) with a neck and a spherical head added, a hex drive cut into the head and a cannula through the whole screw.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `d` | 5.5 mm | S2 GUDID A8-55-0050-1 (stated diameter) | exact |
| `L` | 50 mm | S2 GUDID A8-55-0050-1 (stated length) | exact |
| `pitch` | 2.6 mm | est.: thread pitch | +-0.5 |
| `tip` | 5 mm | est.: tapered tip length | +-2 |
| `cannula` | 2.2 mm | est.: guidewire cannula | +-0.4 |
| `fen_n` | 2 count | est.: cross fenestrations near the tip | +-2 |
| `fen_d` | 1.8 mm | est. | +-0.4 |
| `head_d` | 8 mm | est.: spherical head that seats in the polyaxial tulip | +-1 |
| `neck_d` | 4.5 mm | est. | +-0.5 |
| `drive_af` | 3.5 mm | est.: hex drive across flats | +-0.5 |

## What the evidence pins down

- 5.5 mm diameter, 50 mm long, cannulated and fenestrated (S2)
- porous AM screw, Ti-6Al-4V ELI per ASTM F3001 (S1)

## Still guessed

- thread pitch and form
- head size and drive
- which zone is porous
- fenestration count
- **Plausible, not from evidence:** ring teeth stand in for the helical thread
- **Plausible, not from evidence:** tapered tip
- **Plausible, not from evidence:** spherical head with a flat top and hex drive
- **Plausible, not from evidence:** cannula
- **Plausible, not from evidence:** the tulip, set screw and rod are machined and not modeled

## Model and FT-1

- Bounding box 8.0 × 8.0 × 57.1 mm, volume 0.8 cm³ (None g in Ti-6Al-4V ELI (ASTM F3001) by handbook density; 2.2 g in AlSi10Mg), valid solid: True.
- **FT-1:** fits full size on T3 (112 x 51 mm, 11 mm tall).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 1.38 (up axis y, height 7.99 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.625 (up axis y, height 7.99 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.363 (up axis y, height 7.99 mm)
- Fine features: none flagged

## Printing it on FT-1

The whole part fits FT-1 at full size on T3 (112 x 51 mm, 11 mm tall). Print it lying on its side; the thread teeth, the cannula and the head are the features to check.

## Regulatory route

- Regulator: FDA 510(k) K242827 (2025-10)
