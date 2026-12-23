# V-22 main landing gear door-stop repair fitting (FRCE): reconstruction

Repair fitting for the V-22 Osprey main landing gear, delivered to the V-22 support team in 2025 (S1); an official calls it a doorstop for the landing gear door.

Catalog row `frce-v22-mlg-repair-fitting` in [`../catalog.md`](../catalog.md). Process LPBF, material Aluminum powder (alloy not stated); AlSi10Mg stand-in. **Fidelity D**: S1 gives only the function (a door stop for the landing gear door) and the material; no photo or dimension is published, so the shape is a plausible stop bracket.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`frce-v22-mlg-repair-fitting.step`](frce-v22-mlg-repair-fitting.step), [`frce-v22-mlg-repair-fitting.stl`](frce-v22-mlg-repair-fitting.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [FRCE delivers first metal 3D printed parts to fleet](https://www.dvidshub.net/news/563693/frce-delivers-first-metal-3d-printed-parts-fleet) (US Navy Fleet Readiness Center East (via DVIDS), 2026-04-27) | US-gov public domain | names the part: V-22 main landing gear repair fitting, 'basically a doorstop for the landing gear door when it comes up', aluminum; no dimensions or photo |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

Only the part's name, function and material are published (S1). A base plate with four bolt holes carries a stop block and a gusset; sizes are chosen for a hand-held part (about 70 x 40 x 35 mm).

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `base_l` | 70 mm | est.: palm-size fitting | +-30 mm |
| `base_w` | 40 mm | est. | +-15 mm |
| `base_t` | 5 mm | est. | +-2 mm |
| `stop_h` | 30 mm | est.: stop standing above the base | +-12 mm |
| `stop_w` | 25 mm | est. | +-10 mm |
| `stop_t` | 8 mm | est. | +-3 mm |
| `bolt_hole` | 6.5 mm | est.: M6 clearance | +-2 mm |
| `pad_dia` | 18 mm | est.: rubber or contact pad seat | +-6 mm |

## What the evidence pins down

- the part is a fitting for the V-22 main gear door that stops the door as it rises; aluminum

## Still guessed

- every dimension and feature
- **Plausible, not from evidence:** the whole shape: base plate with four bolt holes, a stop block with a gusset, and a through hole in the block
- **Plausible, not from evidence:** all dimensions

## Model and FT-1

- Bounding box 70.0 × 40.0 × 35.0 mm, volume 20.1 cm³ (None g in Aluminum powder (alloy not stated); AlSi10Mg stand-in by handbook density; 53.6 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.429x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.314 (up axis z, height 35.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.429 (up axis z, height 35.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.281 (up axis y, height 40.0 mm)
- Fine features: none flagged
- Full-size section that fits: the base plate with the gusset (70 x 40 x 11 mm) at full size on the T3 plate

## Printing it on FT-1

About 70 x 40 x 35 mm: no axis-aligned orientation fits the 11 mm (T3) or 15 mm (D40) height at full size, so best whole-part scale is 0.43 on D40. Print the **base plate with the gusset cut off at 11 mm** at full size on the T3 plate, or the whole part at the scale FT-1's fit report gives. Treat the shape as a stand-in only (grade D).
