# A350 cargo door surround structural titanium frame section (near-net preform, envelope): reconstruction

Structural titanium frame sections of the A350 cargo door surround, built near-net by wire-plasma DED and machined; unnamed qualified supplier.

Catalog row `airbus-a350-cargo-door-surround-wded-titanium` in [`../catalog.md`](../catalog.md). Process DED-wire-plasma, material Ti-6Al-4V. **Fidelity D**: Airbus says wire-DED parts up to 7 m long are possible and that parts in the cargo door surround replace forgings (S1); no part is dimensioned. A curved L-section frame of about 1.2 m with machining stock stands in.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`airbus-a350-cargo-door-surround-wded-titanium.step`](airbus-a350-cargo-door-surround-wded-titanium.step), [`airbus-a350-cargo-door-surround-wded-titanium.stl`](airbus-a350-cargo-door-surround-wded-titanium.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [How Airbus is pioneering aircraft manufacturing with titanium 3D printing](https://www.airbus.com/en/newsroom/stories/2026-01-how-airbus-is-pioneering-aircraft-manufacturing-with-titanium-3d-printing) (Airbus, 2026-01-22) | copyrighted, cited only | context and stated facts only; no image committed |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

A 1.2 m curved L-section (110 mm web, 80 mm flange, 14 and 16 mm thick preform walls) on a 2 m arc is drawn as the preform of a frame segment. Wire-DED is much coarser than LPBF, so this part is outside FT-1's process scope anyway.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `chord` | 1200 mm | est.: plausible, no published value; w-DED parts reach 7 m (S1) | +-50 % |
| `radius` | 2000 mm | est.: plausible, no published value; fuselage-wide arc | +-30 % |
| `web_h` | 110 mm | est.: plausible, no published value | +-30 % |
| `web_t` | 14 mm | est.: plausible, no published value; preform web with machining stock | +-40 % |
| `flange_w` | 80 mm | est.: plausible, no published value | +-30 % |
| `flange_t` | 16 mm | est.: plausible, no published value | +-40 % |
| `pads` | 4 mm | est.: plausible, no published value | +-30 % |
| `pad_dia` | 60 mm | est.: plausible, no published value | +-30 % |

## What the evidence pins down

- Airbus: titanium wire-DED parts in the A350 cargo door surround replace forgings, ultrasonic inspection at Testia Bremen, machined in Airbus factories; w-DED parts up to 7 m long (S1)

## Still guessed

- alloy, true part size and section, machining stock
- **Plausible, not from evidence:** frame size and section; the actual cargo-door surround frames are larger and 3D-curved, with machined pockets

## Model and FT-1

- Bounding box 198.2 × 1266.0 × 80.0 mm, volume 3220.7 cm³ (14267.7 g in Ti-6Al-4V by handbook density; 8599.2 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.0903x on T3 (112 x 51 mm, 11 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.0903 (up axis z, height 80.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.0283 (up axis z, height 80.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.0164 (up axis z, height 80.0 mm)
- Fine features: none flagged
- Full-size section that fits: a 100 x 50 mm, 11 mm tall cut of the preform's web and flange corner, at full size on T3

## Printing it on FT-1

At 1.2 m the frame is far beyond FT-1 (about 0.09 scale on T3 as a whole, where its 14 mm walls are 1.3 mm). w-DED preforms have 3 to 5 mm bead widths, so an LPBF copy is a geometry model only. Print the web-flange corner section at full size on T3.
