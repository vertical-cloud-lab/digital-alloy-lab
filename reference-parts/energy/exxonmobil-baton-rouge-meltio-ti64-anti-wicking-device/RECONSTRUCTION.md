# ExxonMobil Baton Rouge anti-wicking device for thermocouple wiring, Ti-6Al-4V by wire-laser DED (Meltio M600): body and lid: reconstruction

Barrier on a thermocouple run in a refinery: process oil that wicks along the thermocouple wires stops here instead of reaching the instrument cabinet. The printed titanium version replaced a machined one at 42% lower cost and in 58.8 h (S1, S2).

Catalog row `exxonmobil-baton-rouge-meltio-ti64-anti-wicking-device` in [`../catalog.md`](../catalog.md). Process Wire-laser DED (Meltio M600), non-planar, material Ti-6Al-4V. **Fidelity D**: S1 and S2 describe the device's parts (a body with a 75 degree overhang limit, lateral clamping wings, a lid with hollow perimeters for sealant), its function and the print, with a photo and no dimensions. The 75 degree wall angle is the only sourced geometric value; every size is plausible.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`exxonmobil-baton-rouge-meltio-ti64-anti-wicking-device.step`](exxonmobil-baton-rouge-meltio-ti64-anti-wicking-device.step), [`exxonmobil-baton-rouge-meltio-ti64-anti-wicking-device.stl`](exxonmobil-baton-rouge-meltio-ti64-anti-wicking-device.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Meltio case study highlights DED success at ExxonMobil refinery](https://www.metal-am.com/meltio-case-study-highlights-ded-success-at-exxonmobil-refinery/) (Metal AM magazine, 2026) | copyrighted, cited only | Ti-6Al-4V anti-wicking device on a Meltio M600, four per build, unit cost down 42%, lead time from six weeks to under 60 h (catalog row; the page refused the runner this time) |
| S2 | [ExxonMobil refinery reduces part costs by 42% with titanium 3D printing](https://www.digitalengineering247.com/article/exxonmobil-refinery-reduces-part-costs-by-42-with-titanium-3d-printing/additive-manufacturing) (Digital Engineering 24/7, 2026) | copyrighted, cited only | stops oil wicking up thermocouple wires into the instrument cabinet; main body redesigned to a 75 degree overhang limit; lateral clamping wings; lid with hollow perimeters that hold a silicone sealant; leak-proof under vibration; titanium wire on a Meltio M600, about 90 min of inerting, 7 min minimum layer time, four per batch on a 316LSi fixture, non-planar; 4-6 weeks to 58.8 h, cost down 42% |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. S2 describes the device's parts and function; S1 and S2 give the print and the savings. Only the 75 degree overhang limit is a number.
2. The body is a tapered box whose side walls lean in at 75 degrees from horizontal, with a 3 mm wall, two clamping wings with slots at its base, a gland boss through the floor and one through an end wall.
3. The lid is a plate with a locating lip and a sealant channel around its edge, drawn above the body.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `body_l` | 70 mm | est.: body length across the wings' axis | +-20 |
| `body_w` | 44 mm | est. | +-12 |
| `body_h` | 42 mm | est. | +-12 |
| `wall` | 3 mm | est.: wire-laser DED wall (one or two beads) | +-1 |
| `taper` | 75 deg | S2 (redesigned to a 75 degree overhang limit); applied to the body's side walls | +-0 |
| `wing_l` | 22 mm | est.: each clamping wing beyond the body | +-8 |
| `wing_t` | 5 mm | est. | +-2 |
| `slot_w` | 7 mm | est.: clamp bolt slot (M6) | +-2 |
| `gland_od` | 18 mm | est.: thermocouple-side and cabinet-side gland bosses | +-5 |
| `gland_id` | 9 mm | est. | +-3 |
| `lid_t` | 5 mm | est. | +-2 |
| `seal_w` | 3 mm | est.: sealant channel in the lid's perimeter (S2: hollow perimeters for silicone) | +-1 |

## What the evidence pins down

- keeps oil from wicking up thermocouple wires into the instrument cabinet; leak-proof under vibration (S2)
- main body with a 75 degree overhang limit, lateral clamping wings, a lid with hollow perimeters for silicone sealant (S2)
- Ti-6Al-4V wire on a Meltio M600, four per batch, non-planar; 58.8 h instead of 4-6 weeks; cost down 42% (S1, S2)

## Still guessed

- every dimension
- the internal layout of the wire chamber
- where the wires enter and leave
- **Plausible, not from evidence:** 70 x 44 x 42 mm body, 3 mm walls
- **Plausible, not from evidence:** 22 mm clamping wings with M6 slots
- **Plausible, not from evidence:** 18 mm gland bosses below (thermocouple) and at one end (cabinet)
- **Plausible, not from evidence:** 5 mm lid with a 3 mm sealant channel around its edge, drawn 12 mm above the body

## Model and FT-1

- Bounding box 114.0 × 44.0 × 71.0 mm, volume 42.4 cm³ (187.8 g in Ti-6Al-4V by handbook density; 113.2 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.311x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.25 (up axis y, height 44.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.311 (up axis y, height 44.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.181 (up axis y, height 44.0 mm)
- Fine features: none flagged
- Full-size section that fits: the whole body (114 x 44 x 42 mm) is too tall for FT-1; a full-size 11 mm slab across the body and both wings on T3

## Printing it on FT-1

The device is about 114 x 44 x 54 mm with the lid. FT-1's LPBF is a different process from the Meltio wire-laser DED, but the
75 degree self-supporting walls and the lid's sealant channel are printable shapes: a full-size 11 mm slab through the body and
wings fits T3. The lab's titanium work would make a Ti-6Al-4V version possible.
