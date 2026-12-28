# Conflux AlSi10Mg heat exchanger (cross-flow microchannel core block, concept): reconstruction

Compact AM heat exchangers for hydrogen-electric aircraft thermal management, printed by Conflux in AlSi10Mg on EOS machines.

Catalog row `conflux-eos-alsi10mg-heat-exchangers` in [`../catalog.md`](../catalog.md). Process LPBF, material AlSi10Mg. **Fidelity D**: S1 is a customer-story page with no geometry; the size and channel pattern are those of a typical LPBF cross-flow core, with fins and channels near AM limits.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`conflux-eos-alsi10mg-heat-exchangers.step`](conflux-eos-alsi10mg-heat-exchangers.step), [`conflux-eos-alsi10mg-heat-exchangers.stl`](conflux-eos-alsi10mg-heat-exchangers.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Helping Pioneer Zero-Emission Aviation with 3D Printed Thermal Management](https://www.eos.info/industries/customer-success-stories/aviation/helping-pioneer-zero-emission-aviation-with-3d) (EOS, ) | copyrighted, cited only | context and stated facts only; no image committed |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

A 60 x 50 x 24 mm cross-flow core (kept small so the STEP stays a few MB; a real core is larger) of alternating 1.4 mm channel layers (0.5 mm walls), is used (channels open on the faces; headers not drawn). The channels are the FT-1-relevant feature: a 1.4 mm channel and a 0.5 mm wall are close to FT-1's resolution.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `core_x` | 60 mm | est.: plausible, no published value | +-40 % |
| `core_y` | 50 mm | est.: plausible, no published value | +-40 % |
| `core_z` | 24 mm | est.: plausible, no published value | +-40 % |
| `chan_w` | 1.4 mm | est.: plausible, no published value; hot-side channel width | +-40 % |
| `chan_h` | 1.4 mm | est.: plausible, no published value | +-40 % |
| `wall` | 0.5 mm | est.: plausible, no published value; thin AM wall near FT-1 limit | +-40 % |

## What the evidence pins down

- EOS/Conflux describe AlSi10Mg LPBF heat exchangers for zero-emission aviation thermal management; the page gives no geometry (S1)

## Still guessed

- all geometry; Conflux's real cores use fine wavy or gyroid channels
- **Plausible, not from evidence:** core size, 1.4 mm channels, 0.5 mm walls, layer stack of alternating flow directions, headers: all drawn for the concept type

## Model and FT-1

- Bounding box 60.0 × 50.0 × 24.0 mm, volume 38.0 cm³ (101.5 g in AlSi10Mg by handbook density; 101.5 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.458x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.458 (up axis z, height 24.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.458 (up axis z, height 24.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.3 (up axis y, height 50.0 mm)
- Fine features: smallest wall 0.229 mm at 0.458 scale: near FT-1's resolution (< 0.4 mm, est.); smallest channel/hole 0.642 mm at 0.458 scale: near FT-1's resolution (< 0.8 mm, est.)
- Full-size section that fits: a 40 x 40 mm, 11 mm tall block of four channel layers at full size on T3, to test powder clearing and wall thickness

## Printing it on FT-1

The modeled core is 60 x 50 x 24 mm and is too tall for T3 (11 mm) at full size, so the whole block goes at about 0.46 scale on D40 (channels 0.6 mm, walls 0.2 mm: at the limit). The useful FT-1 print is a full-size core block of 4 channel layers (40 x 40 x 11 mm) in AlSi10Mg, which tests the actual 1.4 mm channels and 0.5 mm walls.
