# A380 spoiler actuator hydraulic valve block (envelope with ports and internal passages): reconstruction

Hydraulic valve block of a spoiler actuator (primary flight control) on the A380; AM lets the passages curve and the block shed weight.

Catalog row `a380-liebherr-spoiler-actuator-valve-block` in [`../catalog.md`](../catalog.md). Process LPBF, material Ti-6Al-4V. **Fidelity D**: press photos only (S1); no dimensions or pressure published. Block size is estimated from typical aircraft servo-valve manifolds; ports and passages are plausible.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`a380-liebherr-spoiler-actuator-valve-block.step`](a380-liebherr-spoiler-actuator-valve-block.step), [`a380-liebherr-spoiler-actuator-valve-block.stl`](a380-liebherr-spoiler-actuator-valve-block.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [World premiere: first 3D printed primary flight control component flown on an Airbus aircraft](https://3dprint.com/171292/3d-print-hydraulic-aircraft-part/) (Liebherr / 3DPrint.com coverage, 2017-04-14) | copyrighted, cited only | context and stated facts only; no image committed |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

No dimensions are published. A 110 x 64 x 52 mm near-net block with a 14 mm spool bore, four top ports, two side ports, drilled 5 mm passages and two 5 mm drilled-line stand-ins for curved passages is used.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `block_l` | 110 mm | est.: plausible, no published value | +-30 % |
| `block_w` | 64 mm | est.: plausible, no published value | +-30 % |
| `block_h` | 52 mm | est.: plausible, no published value | +-30 % |
| `spool_bore` | 14 mm | est.: plausible, no published value | +-30 % |
| `port_dia` | 9 mm | est.: plausible, no published value; about 3/8 in tube | +-30 % |
| `drill_dia` | 5 mm | est.: plausible, no published value | +-40 % |
| `curve_dia` | 5 mm | est.: plausible, no published value | +-40 % |
| `curve_r` | 14 mm | est.: plausible, no published value | +-50 % |
| `flange_t` | 8 mm | est.: plausible, no published value | +-50 % |
| `bolt_dia` | 6.5 mm | est.: plausible, no published value | +-30 % |
| `skin` | 3 mm | est.: plausible, no published value; near-net skin over passages | +-50 % |

## What the evidence pins down

- Liebherr and Chemnitz University of Technology report a titanium valve block for the A380 spoiler actuator, the first AM primary flight control part to fly on an Airbus aircraft

## Still guessed

- all sizes and every internal passage
- **Plausible, not from evidence:** external size, port count and positions
- **Plausible, not from evidence:** the spool bore and the drilled and curved internal passages (first-principles layout, no pressure or flow data)

## Model and FT-1

- Bounding box 144.0 × 64.1 × 52.1 mm, volume 346.0 cm³ (1532.7 g in Ti-6Al-4V by handbook density; 923.8 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.245x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.211 (up axis z, height 52.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.245 (up axis z, height 52.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.144 (up axis y, height 64.0 mm)
- Fine features: none flagged
- Full-size section that fits: an 11 mm-thick, 100 x 50 mm slab from the top face, with the 9 mm port counterbores and 5 mm drilled passages, on T3 at full size

## Printing it on FT-1

The block with ears is 144 x 64 x 52 mm and 52 mm tall, so the whole part fits only at about 0.25 scale on D40 (the 5 mm passages become 1.2 mm, borderline for powder clearing). Better: print the top 11 mm slab (100 x 50 mm) at full size on T3, which carries the 9 mm port counterbores and the tops of the 5 mm drilled passages, and flow-test it. Titanium is not an FT-1 alloy yet.
