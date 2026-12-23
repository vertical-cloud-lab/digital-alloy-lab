# Safran Aero Boosters LEAP lubrication unit casing (one-piece LPBF aluminum; EASA/FAA certified 2019): reconstruction

The casing of the LEAP engine's lubrication unit, which houses the oil pump stages and filtration. Safran Aero Boosters had it printed in aluminum by laser powder bed fusion (by AGS Fusion) to replace a foundry casting with the same alloy and interfaces; the unit was certified by EASA and FAA in June 2019 and the first printed unit went into service on a LEAP-1A on an A320neo (S1). Safran classes it as a class B part (S2).

Catalog row `safran-leap-lubrication-unit-am-casing` in [`../catalog.md`](../catalog.md). Process LPBF, material AlSi10Mg. **Fidelity D**: the sources give the part, process, alloy family and certification but no dimension or drawing; the casing layout and size are estimates.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`safran-leap-lubrication-unit-am-casing.step`](safran-leap-lubrication-unit-am-casing.step), [`safran-leap-lubrication-unit-am-casing.stl`](safran-leap-lubrication-unit-am-casing.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Safran obtains certification for LEAP engine lubrication unit made using additive manufacturing](https://www.safran-group.com/pressroom/safran-obtains-certification-leapr-engine-lubrication-unit-made-using-additive-manufacturing-2019-06-17) (Safran, 2019-06-17) | copyrighted, cited only | printed aluminum casing, same alloy and interfaces as the casting, AGS Fusion, 14 test parts (page refused the runner; via search summary) |
| S2 | [AMAA 2026: Safran scales additive manufacturing across flight-critical engine parts](https://3dprintingindustry.com/news/amaa-2026-safran-scales-additive-manufacturing-across-flight-critical-engine-parts-252495/) (3D Printing Industry, 2026-07-07) | copyrighted, cited only | aluminum L-PBF class B part |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. No dimension is public; the casing is drawn at a plausible 260 x 110 x 120 mm with an 18 mm edge radius.
2. Three 56 mm pump-stage bores run through the width; a 9 mm gallery joins them and branches to a 70 mm filter
   boss; three 16 mm ports on bosses on top; a mounting pad with six M8 holes underneath (all est.).

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `length` | 260 mm | est.: casing length holding several pump stages in line | +-80 mm |
| `width` | 110 mm | est. | +-40 mm |
| `height` | 120 mm | est. | +-40 mm |
| `bore` | 56 mm | est.: pump-stage bores (three, through) | +-15 mm |
| `gallery` | 9 mm | est.: integral oil galleries | +-3 mm |
| `port` | 16 mm | est.: oil port bores on bosses | +-5 mm |
| `filter_dia` | 70 mm | est.: filter housing boss | +-20 mm |
| `wall` | 4 mm | est.: minimum casing wall around bores and galleries | +-1.5 mm |
| `pad_bolt` | 8.5 mm | est.: M8 clearance holes in the gearbox mounting pad | +-1 mm |

## What the evidence pins down

- a one-piece printed aluminum casing for the LEAP lubrication unit, certified by EASA and FAA in 2019 (S1)
- class B criticality, alternative to casting (S2)

## Still guessed

- all geometry
- the internal gallery routing
- **Plausible, not from evidence:** the whole layout: three pump-stage bores, an oil gallery joining them, three top ports, a filter boss and a gearbox mounting pad
- **Plausible, not from evidence:** every dimension
- **Plausible, not from evidence:** AlSi10Mg: S1 says the same aluminum alloy as the casting it replaced

## Model and FT-1

- Bounding box 300.0 × 158.0 × 147.0 mm, volume 3022.4 cm³ (8069.8 g in AlSi10Mg by handbook density; 8069.8 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.102x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.0748 (up axis z, height 147.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.102 (up axis z, height 147.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.0665 (up axis y, height 158.0 mm)
- Fine features: none flagged
- Full-size section that fits: a full-size 11 mm slice through the gallery and two pump bores (about 108 x 47 mm cut from the casing) on the T3 plate

## Printing it on FT-1

The casing (about 0.3 m long, est.) does not fit FT-1 whole. A full-size 11 mm slice through the gallery and two pump
bores fits the T3 plate in AlSi10Mg, close to the flight part's aluminum, and shows the integral 9 mm gallery.
