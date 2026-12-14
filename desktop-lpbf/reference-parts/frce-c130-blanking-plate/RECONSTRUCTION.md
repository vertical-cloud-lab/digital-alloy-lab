# C-130 Hercules blanking plate (FRCE): reconstruction

Blanking plate that closes an opening on the C-130 Hercules; delivered to the C-130 support team in 2025 (S1).

Catalog row `frce-c130-blanking-plate` in [`../catalog.md`](../catalog.md). Process LPBF, material Aluminum powder (alloy not stated); AlSi10Mg stand-in. **Fidelity D**: S1 names the part and material only; the shape is a plausible blanking (cover) plate.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`frce-c130-blanking-plate.step`](frce-c130-blanking-plate.step), [`frce-c130-blanking-plate.stl`](frce-c130-blanking-plate.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [FRCE delivers first metal 3D printed parts to fleet](https://www.dvidshub.net/news/563693/frce-delivers-first-metal-3d-printed-parts-fleet) (US Navy Fleet Readiness Center East (via DVIDS), 2026-04-27) | US-gov public domain | names the part (blanking plate for the C-130 Hercules), aluminum; no dimensions or photo |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

No photo or dimension is published (S1). A 110 x 70 mm rounded-rectangle plate with a 6 mm rim and 12 clearance holes stands in.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `plate_l` | 110 mm | est.: access-opening cover | +-50 mm |
| `plate_w` | 70 mm | est. | +-30 mm |
| `plate_t` | 2.5 mm | est. | +-1 mm |
| `rim_w` | 8 mm | est.: bolt flange width | +-3 mm |
| `rim_h` | 6 mm | est.: stiffening rim height | +-3 mm |
| `bolt` | 4.5 mm | est.: #8 clearance | +-1 mm |
| `nbolt` | 10 mm | est. | +-4 |

## What the evidence pins down

- aluminum blanking plate for the C-130, delivered 2025

## Still guessed

- everything geometric
- **Plausible, not from evidence:** 110 x 70 mm outline, 2.5 mm plate, stiffening rim, 12 bolt holes
- **Plausible, not from evidence:** all dimensions

## Model and FT-1

- Bounding box 110.0 × 70.0 × 8.5 mm, volume 21.2 cm³ (None g in Aluminum powder (alloy not stated); AlSi10Mg stand-in by handbook density; 56.5 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.671x on T3 (112 x 51 mm, 11 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.671 (up axis z, height 8.5 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.291 (up axis z, height 8.5 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.189 (up axis y, height 70.0 mm)
- Fine features: none flagged
- Full-size section that fits: the whole plate at full size (110 x 70 mm) is too wide for T3's 51 mm; print the 100 x 45 mm half

## Printing it on FT-1

110 x 70 x 8.5 mm: the 70 mm width exceeds the T3 plate's 51 mm, so rotate to a 0.7 scale whole part, or print a **100 x 45 mm half-plate** at full size on T3 (8.5 mm tall fits 11 mm). Thin 2.5 mm plate may curl; add supports under the rim.
