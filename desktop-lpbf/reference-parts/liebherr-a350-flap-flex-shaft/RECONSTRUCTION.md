# A350 flap flex shaft (slotted-tube flexible coupling envelope): reconstruction

Flexible shaft on the A350 flap system: drives a position sensor from the active differential gearbox and absorbs misalignment. Airbus approved serial AM production in 2024.

Catalog row `liebherr-a350-flap-flex-shaft` in [`../catalog.md`](../catalog.md). Process LPBF, material Ti-6Al-4V. **Fidelity D**: photos only (S1); the length and diameter are not published. A slotted hollow shaft with end drives, sized for a sensor drive, is a plausible stand-in.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`liebherr-a350-flap-flex-shaft.step`](liebherr-a350-flap-flex-shaft.step), [`liebherr-a350-flap-flex-shaft.stl`](liebherr-a350-flap-flex-shaft.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Airbus approves serialized 3D printing of complex A350 flex shaft from Liebherr](https://3dprint.com/310529/airbus-approves-serialized-3d-printing-of-complex-a350-flex-shaft-from-liebherr/) (3DPrint.com, 2024-06-17) | copyrighted, cited only | context and stated facts only; no image committed |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

A 180 mm hollow shaft with 14 mm end drives and a 9 mm flexible section cut with alternating transverse slots (1.2 mm wide, every 4 mm) is the stand-in.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `length` | 180 mm | est.: plausible, no published value | +-40 % |
| `end_dia` | 14 mm | est.: plausible, no published value | +-30 % |
| `end_len` | 25 mm | est.: plausible, no published value | +-40 % |
| `shaft_dia` | 9 mm | est.: plausible, no published value | +-30 % |
| `bore` | 5 mm | est.: plausible, no published value | +-40 % |
| `slot_pitch` | 4 mm | est.: plausible, no published value | +-30 % |
| `slot_w` | 1.2 mm | est.: plausible, no published value; slot width of the flexible section | +-40 % |
| `slot_depth` | 6.5 mm | est.: plausible, no published value | +-30 % |
| `key_w` | 3 mm | est.: plausible, no published value | +-30 % |

## What the evidence pins down

- Liebherr: the flex shaft transmits rotary motion to a position sensor and compensates angle and axis misalignment between the active differential gearbox and the sensor (S1)

## Still guessed

- length, diameters, slot or helix pattern, end-drive form
- **Plausible, not from evidence:** slotted-tube flexible section and its slot pattern (the Liebherr design is a printed flexible coupling; its true geometry is not public)

## Model and FT-1

- Bounding box 180.0 × 14.0 × 14.0 mm, volume 10.8 cm³ (48.1 g in Ti-6Al-4V by handbook density; 29.0 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.621x on T3 (112 x 51 mm, 11 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.621 (up axis y, height 14.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.198 (up axis y, height 14.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.115 (up axis y, height 14.0 mm)
- Fine features: none flagged
- Full-size section that fits: a 100 mm flexible section on T3 (lying flat) at full size, to test the slot clearance and bending

## Printing it on FT-1

At 180 mm long the whole shaft does not fit T3 (112 x 51) flat, so print it at 0.6 scale (slots 0.72 mm, near the resolution) or print the 100 mm, 9 mm-diameter flexible section only, which lies flat on T3 at full size (the 14 mm ends do not fit the 11 mm height). Upright on D40 it is 180 mm, too tall.
